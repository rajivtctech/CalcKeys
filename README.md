# CalcKeys — Excel-style keyboard shortcuts for LibreOffice Calc

A LibreOffice extension (`.oxt`) that makes Calc respond to the Windows keyboard shortcuts
Microsoft Excel users already know: Ctrl+R fills right, Ctrl+9 hides rows, F12 is Save As,
Alt+= is AutoSum, Ctrl+Shift+V pastes values, F4 repeats the last action, and more.
Only Calc is changed; Writer, Impress and Draw keep their own shortcuts.

Status: **v0.1.0, pre-release.** Tested on LibreOffice 26.2 / Linux. Windows testing and the
User Guide are still to come.

## Install

Double-click `CalcKeys-0.1.0.oxt`, or use *Tools ▸ Extension Manager ▸ Add* in LibreOffice.
The release zip also contains `install.sh` (Linux) and `install.bat` (Windows).
To switch it off: *Tools ▸ Extension Manager ▸ CalcKeys ▸ Disable*.

## Build and test

```sh
python3 tools/build.py          # build/CalcKeys-<ver>.oxt and .zip
python3 tests/test_keys.py      # installs into a throwaway profile, checks every binding
                                # and sends real key presses (needs python3-uno)
```

All key bindings come from one table, [`mapping.tsv`](mapping.tsv). The design and the full
key table are in [`SPEC.md`](SPEC.md).

## Licence

Mozilla Public License 2.0, the same licence as LibreOffice. © 2026 Rajiv Tyagi, T&C Technology.

Excel is a trademark of Microsoft Corporation. CalcKeys is not affiliated with Microsoft.
