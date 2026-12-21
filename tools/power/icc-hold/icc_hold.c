// SPDX-License-Identifier: GPL-2.0-only
/*
 * icc_hold: debugging aid. Holds a maximum interconnect vote on every path
 * declared ("interconnects" property) by the given devicetree nodes, until
 * the module is unloaded. Used to find which path a device needs across
 * suspend/resume once the boot-time bandwidth floors are gone.
 *
 *   insmod icc_hold.ko all=1                      every node with interconnects
 *   insmod icc_hold.ko nodes=/soc@0/ufshc@1d84000,/soc@0/pci@1c08000
 *   insmod icc_hold.ko all=1 skip=/cpus/cpu@0     everything but some nodes
 *   insmod icc_hold.ko nodes=/soc@0/ufshc@1d84000 index=1   only path 1
 *   optional: tag=7 (QCOM_ICC_TAG_ALWAYS, default) or tag=3 (ACTIVE_ONLY)
 *
 * clks= also keeps the named clocks of each nodes= node enabled, through
 * suspend, until unload (book4-el2-sleep, 1 December 2026):
 *   insmod icc_hold.ko nodes=/soc@0/ufshc@1d84000 tag=3 clks=ref_clk
 * UFS's ref_clk is RPMh clk8 (LN_BB_CLK3), which votes in the sleep set too.
 * Before f07317a8d57f ("scsi: ufs: ufs-qcom: Enable only lane clocks in lane
 * clock APIs") ufs-qcom leaked enables on it, so it never went off. With the
 * fix it goes off in s2idle, and the UFS PHY then sometimes fails to come
 * back on resume (root disk lost). One enable held here restores the old
 * state with a bounded count. Cost: XO shutdown (AOSD) is blocked, which
 * aoss_cxsd_only disables anyway; CXSD is unaffected.
 *
 * suspend_only=1 keeps interconnect votes at 0 while awake (so DDR/LLCC/NOC
 * can scale down instead of being pinned at max), raises peak INT_MAX on
 * PM_SUSPEND_PREPARE / PM_HIBERNATION_PREPARE, and drops back to 0 on
 * PM_POST_SUSPEND / PM_POST_HIBERNATION. Clocks from clks= remain held.
 */
#include <linux/clk.h>
#include <linux/err.h>
#include <linux/interconnect.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include <linux/string.h>
#include <linux/suspend.h>

#define MAX_PATHS 256
#define MAX_ARGS 64

static bool all;
module_param(all, bool, 0444);
MODULE_PARM_DESC(all, "hold the paths of every DT node with an interconnects property");

static char *nodes[MAX_ARGS];
static int nodes_n;
module_param_array(nodes, charp, &nodes_n, 0444);
MODULE_PARM_DESC(nodes, "comma-separated DT node paths whose interconnect paths to hold");

static char *skip[MAX_ARGS];
static int skip_n;
module_param_array(skip, charp, &skip_n, 0444);
MODULE_PARM_DESC(skip, "with all=1: DT node paths (or prefixes) to leave alone");

static int path_index = -1;
module_param_named(index, path_index, int, 0444);
MODULE_PARM_DESC(index, "with nodes=: hold only this path index of each node (-1 = all)");

static unsigned int tag = 7;
module_param(tag, uint, 0444);
MODULE_PARM_DESC(tag, "interconnect tag (7 = always, 3 = active only)");

static char *clks[MAX_ARGS];
static int clks_n;
module_param_array(clks, charp, &clks_n, 0444);
MODULE_PARM_DESC(clks, "with nodes=: clock names of each node to keep enabled (e.g. ref_clk)");

static bool suspend_only;
module_param(suspend_only, bool, 0444);
MODULE_PARM_DESC(suspend_only, "hold interconnect peak votes only across PM suspend/resume (0 while awake)");

static struct clk *held_clks[MAX_ARGS];
static int nclks;

static struct platform_device *pdev;
static struct icc_path *paths[MAX_PATHS];
static int npaths;
static bool bw_held;
static bool pm_nb_registered;

static void set_all_bw(bool hold)
{
	u32 avg = hold ? 1 : 0;
	u32 peak = hold ? INT_MAX : 0;
	int i, ret;

	for (i = 0; i < npaths; i++) {
		ret = icc_set_bw(paths[i], avg, peak);
		if (ret)
			pr_warn("icc_hold: path %d: set_bw(%u, %u) failed (%d)\n",
				i, avg, peak, ret);
	}
	bw_held = hold;
}

static int icc_hold_pm_notify(struct notifier_block *nb, unsigned long action,
			      void *data)
{
	switch (action) {
	case PM_SUSPEND_PREPARE:
	case PM_HIBERNATION_PREPARE:
		if (!bw_held) {
			set_all_bw(true);
			pr_info("icc_hold: raised %d path(s) for suspend\n", npaths);
		}
		break;
	case PM_POST_SUSPEND:
	case PM_POST_HIBERNATION:
		if (bw_held) {
			set_all_bw(false);
			pr_info("icc_hold: released %d path(s) after resume\n", npaths);
		}
		break;
	}
	return NOTIFY_DONE;
}

static struct notifier_block icc_hold_pm_nb = {
	.notifier_call = icc_hold_pm_notify,
};

static bool skipped(const char *full)
{
	int i;

	for (i = 0; i < skip_n; i++)
		if (!strncmp(full, skip[i], strlen(skip[i])))
			return true;
	return false;
}

static void hold_node(struct device_node *np, int only)
{
	char *full;
	int idx;

	full = kasprintf(GFP_KERNEL, "%pOF", np);
	if (!full)
		return;
	if (skipped(full))
		goto out;

	pdev->dev.of_node = np;
	for (idx = 0; idx < 16 && npaths < MAX_PATHS; idx++) {
		struct icc_path *p = of_icc_get_by_index(&pdev->dev, idx);

		if (IS_ERR_OR_NULL(p))
			break;
		if (only >= 0 && idx != only) {
			icc_put(p);
			continue;
		}
		icc_set_tag(p, tag);
		/*
		 * Peak is aggregated as a maximum, average as a sum: a maximum
		 * peak pins the path, while a maximum average on many paths
		 * would overflow the u32 sum and wrap to a small value.
		 */
		if (icc_set_bw(p, suspend_only ? 0 : 1, suspend_only ? 0 : INT_MAX)) {
			pr_warn("icc_hold: %s path %d: set_bw failed\n", full, idx);
			icc_put(p);
			continue;
		}
		paths[npaths++] = p;
		bw_held = !suspend_only;
		pr_info("icc_hold: holding %s path %d\n", full, idx);
	}
	pdev->dev.of_node = NULL;
out:
	kfree(full);
}

static void hold_clks(struct device_node *np)
{
	int i;

	for (i = 0; i < clks_n && nclks < MAX_ARGS; i++) {
		struct clk *c = of_clk_get_by_name(np, clks[i]);

		if (IS_ERR(c)) {
			pr_warn("icc_hold: %pOF clock %s: get failed (%ld)\n",
				np, clks[i], PTR_ERR(c));
			continue;
		}
		if (clk_prepare_enable(c)) {
			pr_warn("icc_hold: %pOF clock %s: enable failed\n", np, clks[i]);
			clk_put(c);
			continue;
		}
		held_clks[nclks++] = c;
		pr_info("icc_hold: holding %pOF clock %s\n", np, clks[i]);
	}
}

static int __init icc_hold_init(void)
{
	struct device_node *np;
	int i;

	pdev = platform_device_register_simple("icc-hold", PLATFORM_DEVID_NONE, NULL, 0);
	if (IS_ERR(pdev))
		return PTR_ERR(pdev);

	if (all) {
		for_each_node_with_property(np, "interconnects")
			hold_node(np, -1);
	}
	for (i = 0; i < nodes_n; i++) {
		np = of_find_node_by_path(nodes[i]);
		if (!np) {
			pr_warn("icc_hold: no node %s\n", nodes[i]);
			continue;
		}
		hold_node(np, path_index);
		hold_clks(np);
		of_node_put(np);
	}
	if (suspend_only && npaths > 0) {
		int ret = register_pm_notifier(&icc_hold_pm_nb);

		if (ret) {
			pr_err("icc_hold: register_pm_notifier failed (%d); holding paths continuously\n",
			       ret);
			set_all_bw(true);
		} else {
			pm_nb_registered = true;
		}
	}
	pr_info("icc_hold: holding %d paths (tag %u)%s\n", npaths, tag,
		pm_nb_registered ? " [suspend-only]" : "");
	if (clks_n)
		pr_info("icc_hold: holding %d clocks\n", nclks);
	return 0;
}

static void __exit icc_hold_exit(void)
{
	if (pm_nb_registered) {
		unregister_pm_notifier(&icc_hold_pm_nb);
		pm_nb_registered = false;
	}
	while (nclks) {
		clk_disable_unprepare(held_clks[--nclks]);
		clk_put(held_clks[nclks]);
	}
	if (bw_held)
		set_all_bw(false);
	while (npaths)
		icc_put(paths[--npaths]);
	platform_device_unregister(pdev);
	pr_info("icc_hold: released\n");
}

module_init(icc_hold_init);
module_exit(icc_hold_exit);
MODULE_DESCRIPTION("Hold maximum interconnect votes (and optionally clocks) of DT nodes");
MODULE_LICENSE("GPL");
