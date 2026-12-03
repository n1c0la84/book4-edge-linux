# Book4 Power Graph (`nicola.power-graph`)

Omarchy shell bar widget for the Samsung Galaxy Book4 Edge 14" showing live
battery wattage (`samsung-galaxybook-battery`) and an interactive popup graph
backed by `book4-drain` minute CSVs (`~/.local/state/book4-drain/drain-*.csv`)
and `/var/log/book4-sleep.csv`.

## Install

```bash
cp -a userspace/omarchy/plugins/nicola.power-graph ~/.config/omarchy/plugins/
```

Add `{ "id": "nicola.power-graph" }` to `bar.layout.right` in
`~/.config/omarchy/shell.json` (for example right after `omarchy.power`), then:

```bash
omarchy restart shell
```

## Notes

- Bar readout: live watts (`5.6W`, `+28W` charging, `AC` when full/idle); left-click opens the graph, right-click refreshes.
- Popup: `1h` / `6h` / `24h` / `7d` ranges (`←`/`→`), min–max band, battery % overlay, hover breakdown (CPU%, GPU%, brightness%, top 3 processes), and last sleep summary.
- Hardware-agnostic standalone version: `github.com/n1c0la84/omarchy-power-graph`.
