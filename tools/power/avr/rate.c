// SPDX-License-Identifier: GPL-2.0-only
// Read-only eDP-1 KMS properties and vblank cadence from a non-master fd.
#include <err.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <xf86drm.h>
#include <xf86drmMode.h>

static int property(int fd, uint32_t id, uint32_t type, const char *name)
{
	drmModeObjectProperties *props = drmModeObjectGetProperties(fd, id, type);
	int result = -1;

	if (!props)
		err(1, "get properties");
	for (uint32_t i = 0; i < props->count_props; i++) {
		drmModePropertyRes *prop = drmModeGetProperty(fd, props->props[i]);

		if (prop && !strcmp(prop->name, name))
			result = props->prop_values[i];
		drmModeFreeProperty(prop);
	}
	drmModeFreeObjectProperties(props);
	return result;
}

static double wait_frames(int fd, int pipe, unsigned int frames)
{
	drmVBlank event = {0};
	struct timespec ts;

	event.request.type = DRM_VBLANK_RELATIVE | (pipe << DRM_VBLANK_HIGH_CRTC_SHIFT);
	event.request.sequence = frames;
	if (drmWaitVBlank(fd, &event) || clock_gettime(CLOCK_MONOTONIC, &ts))
		err(1, "vblank");
	return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv)
{
	if (argc != 2)
		errx(1, "usage: rate /dev/dri/cardN");
	int fd = open(argv[1], O_RDWR | O_CLOEXEC);
	if (fd < 0 || drmSetClientCap(fd, DRM_CLIENT_CAP_ATOMIC, 1))
		err(1, "open atomic KMS device");
	drmModeRes *res = drmModeGetResources(fd);
	if (!res)
		err(1, "get resources");

	uint32_t id = 0, crtc = 0;
	for (int i = 0; i < res->count_connectors; i++) {
		drmModeConnector *c = drmModeGetConnectorCurrent(fd, res->connectors[i]);
		if (c && c->connector_type == DRM_MODE_CONNECTOR_eDP &&
		    c->connector_type_id == 1 && c->connection == DRM_MODE_CONNECTED) {
			id = c->connector_id;
			int val = property(fd, id, DRM_MODE_OBJECT_CONNECTOR, "CRTC_ID");
			if (val > 0)
				crtc = val;
		}
		drmModeFreeConnector(c);
	}
	int pipe = 0;
	while (pipe < res->count_crtcs && res->crtcs[pipe] != crtc)
		pipe++;
	if (!crtc || pipe >= res->count_crtcs)
		errx(1, "no active CRTC for eDP-1");
	drmModeFreeResources(res);
	int capable = property(fd, id, DRM_MODE_OBJECT_CONNECTOR, "vrr_capable");
	int enabled = property(fd, crtc, DRM_MODE_OBJECT_CRTC, "VRR_ENABLED");
	double start = wait_frames(fd, pipe, 1);
	double elapsed = wait_frames(fd, pipe, 48) - start;
	if (elapsed <= 0 || elapsed > 2 || elapsed < 0.30)
		errx(1, "invalid vblank interval");
	printf("eDP-1 vrr_capable=%d VRR_ENABLED=%d vblank=%.2f Hz\n", capable, enabled, 48 / elapsed);
	close(fd);
	return 0;
}
