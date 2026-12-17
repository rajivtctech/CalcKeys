# CalcKeys — Specification Sheet

| | |
|---|---|
| Document | SPEC.md |
| Revision | 0.3 — M1, M2 done; M3 Windows done (v0.1.0) |
| Date | 2026-12-17 |
| Author | Rajiv Tyagi, T&C Technology |
| Project type | Internal (no costing sheets; User Guide required) |
| Status | **Agreed 2026-12-17** (O-1…O-8 accepted as proposed). v0.1.0 package built and tested on Linux and Windows 11. |

Working name: **CalcKeys** — *Excel-style keyboard shortcuts for LibreOffice Calc* (O-1).
Folder `~/Documents/CalcKeys`. "Excel" appears only in descriptions ("for Excel users",
"Excel-style"), never in the product name, because Excel is a Microsoft trademark.

---

## 1. Purpose

People who learned spreadsheets on Microsoft Excel keep pressing Excel shortcuts in
LibreOffice Calc. Most of them already do the same thing in Calc (§4.1). The others either
do nothing or do something else, and a few do something unexpected: Ctrl+R right-aligns
instead of filling right, F12 groups rows instead of Save As, and Ctrl+Q quits LibreOffice.

CalcKeys is a **LibreOffice extension (`.oxt`)**. Once installed, Calc responds to Excel's
Windows keyboard shortcuts wherever Calc has a matching function. Uninstalling or disabling
it puts Calc's own shortcuts back.

## 2. Users

| Level | Who | What they need |
|---|---|---|
| Beginner | Office staff moved from Excel to LibreOffice | Install it once; their habits work. No settings. |
| Regular | Daily spreadsheet users | A printable list of what changed, and of Excel keys that have no Calc equivalent. |
| Expert | IT staff deploying to many PCs | Silent install (`unopkg add --shared`), version check, how to override single keys. |

## 3. Scope

### 3.1 In scope (v1.0)

**F-1 Key remapping.** An `Accelerators.xcu` in the extension rebinds Calc keys
(module `com.sun.star.sheet.SpreadsheetDocument` only) to Excel's meaning, per Appendix A.
Writer, Impress and Draw are not touched.

**F-2 Context-dependent keys.** Where one Excel key does different things depending on state,
a small macro shipped in the extension decides. v1 set:
- **F4**: in cell edit mode, cycle `$A$1 → A$1 → $A1 → A1` (Calc already does this); outside
  edit mode, *repeat last action* (Excel behaviour).
- **Ctrl+A**: first press selects the current data region, second press the whole sheet.
- **Backspace** (cell not in edit mode): clear the cell and enter edit mode, with no dialog.
  Calc's default opens the *Delete Contents* dialog.

**F-3 Keys freed.** Calc bindings that would surprise an Excel user and have no Excel meaning
are removed or rebound. The important one is **Ctrl+Q** (Quit in LibreOffice, Quick Analysis
in Excel). See O-4.

**F-2a Edit-mode detection** (found at M2). Calc consults the key table for F4 and Ctrl+A
even while a cell is being edited, so the macros must know which state they are in. There is
no API for this; the macros read two command states instead: *Format ▸ Character*
(`.uno:FontDialog`) and *Superscript* are disabled on a selected cell and enabled while
editing, in the cell or in the input line. Checked on 26.2.7.3 on formula, text and formatted
cells, ranges, and after Enter, Esc and F2. Backspace is not affected, because the cell editor
consumes it before the key table is consulted.

**F-4 On/off.** Enable or disable it in *Tools ▸ Extension Manager*; LibreOffice restarts and
the change takes effect. No in-app toggle in v1.

**F-5 Key card.** An A4 one-page PDF listing every remapped key, and the Excel keys that have
no Calc equivalent. Also linked from the extension's description.

**F-6 User Guide** (house rule): from installing an extension for the first time, through
everyday use, to deployment, per-key overrides, troubleshooting and a full reference table.

### 3.2 Out of scope (v1.0)

- **Alt key tips** (Alt, H, O, I …): these depend on Excel's ribbon and have no counterpart in
  Calc's menus. The Calc *Tabbed* UI has its own Alt accelerators and is left alone.
- **macOS** Excel shortcuts (⌘-based). Possible v1.1 (O-6).
- Excel features that Calc does not have (Flash Fill, Quick Analysis, Excel Tables as objects).
  These keys are listed on the key card as "no equivalent" and left unbound.
- Changing Calc behaviour beyond keys (for example, Enter-moves-down, which Calc already does
  by default).

## 4. Baseline — what Calc does today

Source: the installed **LibreOffice 26.2.7.3** default key table, read from
`/usr/lib/libreoffice/share/registry/main.xcd` and `calc.xcd` (component `Accelerators`,
Calc module and Global node), 2026-12-17. Calc module: 119 bindings; Global: 48.

### 4.1 Already identical to Excel (no work)

Ctrl+C/X/V/Z/Y, Ctrl+S/O/P/W/N, Ctrl+B/I/U, Ctrl+K, Ctrl+H, Ctrl+1 (Format Cells), Ctrl+D (fill
down), Ctrl+; / Ctrl+Shift+; (date / time), Ctrl+\` (show formulas), Ctrl+' (copy formula
above), Ctrl+Shift+L (AutoFilter), Ctrl+Space / Shift+Space, Ctrl+arrows, Ctrl+Shift+arrows,
Ctrl+Home/End (and with Shift), Ctrl+PgUp/PgDn (sheets), Ctrl+[ / Ctrl+] (precedents /
dependents), Ctrl+Backspace (go to active cell), Ctrl+F3 (manage names), Ctrl+Shift+1/3/4/5
(number / date / currency / percent), F2, F7, F8, Shift+F8, F9, Ctrl+F4, Alt+Down.

### 4.2 Different or missing in Calc

Listed in Appendix A with the action CalcKeys takes for each.

## 5. Platforms

| Item | Requirement |
|---|---|
| LibreOffice | 7.6 or later (O-5); developed and tested on 26.2.7.3 |
| OS | Linux and Windows. On both, LibreOffice's `MOD1` = Ctrl and `MOD2` = Alt. |
| Dependencies | None beyond LibreOffice. Macros in LibreOffice Basic, which every install includes. Python needs an extra package on some Linux distributions, so it is not used. |
| Keyboard | US / UK / Indian-English layouts tested. Shifted-symbol keys (Ctrl+Shift+=, Ctrl+Shift+8) need checking on each OS (R-2). |

## 6. Design rules

1. **Calc module only.** Never edit the Global key table, which would change Writer and the other apps too.
2. **Built-in commands first.** Bind a key directly to a `.uno:` command wherever one exists.
   Use a macro only for the context-dependent keys in F-2.
3. **Never lose work.** No key that used to save, undo or confirm may end up doing something
   destructive. Backspace's macro is undoable with Ctrl+Z.
4. **User choices win.** Keys the user set in *Tools ▸ Customize ▸ Keyboard* sit in a higher
   configuration layer and override CalcKeys. The User Guide explains this. CalcKeys never
   writes to the user profile.
5. **Every mapping is traceable.** Each row of Appendix A names the Excel source and the
   `.uno:` command. Every command was checked to exist in the 26.2 command tables.
6. **The key card and Appendix A are generated from one table** (`mapping.tsv`), as are the
   `Accelerators.xcu` and the reference chapter of the User Guide.

## 7. Architecture (outline)

```
CalcKeys.oxt
├── META-INF/manifest.xml
├── description.xml          id, version, LO min version, licence, publisher
├── Accelerators.xcu         generated from mapping.tsv
├── basic/CalcKeys/          F4, Ctrl+A, Backspace macros (dialog.xlb/script.xlb)
└── help/ key card PDF
tools/build.py               mapping.tsv → Accelerators.xcu + key card + guide table; zips .oxt
tests/                       headless soffice + UNO test that each key reaches its command
```

## 8. Deliverables

1. `CalcKeys.oxt` (v1.0)
2. Key card PDF (A4, 1 page)
3. User Guide (PDF + ODT, A4), beginner to expert
4. `mapping.tsv`, build script, tests
5. This SPEC, kept current

## 9. Milestones

| M | Content | Exit test |
|---|---|---|
| ✔ | *Status 2026-12-17: M1 and M2 done. 49 bindings resolve in the Calc shortcut table; 13 real key-press tests pass (`tests/test_keys.py`, throwaway profile, `XToolkitRobot`). `install.sh` install/remove tested. **Windows 11 25H2 + LibreOffice 26.2.7.3 (MSI), 2026-12-17:** `install.bat` install, remove and reinstall work; 49/49 bindings and 13/13 key-press tests pass, run with LibreOffice's bundled Python. Outstanding: M0 Excel check, LibreOffice 7.6 test, M4 guide.* | |
| M0 | Check the Excel column of Appendix A against Microsoft's published list; settle §10 | SPEC Rev 0.2 agreed |
| M1 | Build script; `.oxt` with direct remaps only (Appendix A, "direct" rows) | Installs on 26.2; each key works by hand and in the test |
| M2 | F-2 macros (F4, Ctrl+A, Backspace); F-3 key removal (via a no-op macro, since Ctrl+Q is a Global binding and removing the Calc entry would let it through) | Macros run without changing macro security |
| M3 | Windows test (Win11 VM); LO 7.6 test | Same results on both |
| M4 | Key card + User Guide | Guide reviewed |
| M5 | v1.0 release | — |

## 9a. Packaging and distribution

- `build/CalcKeys-<ver>.oxt`: the extension. Double-click, or *Tools ▸ Extension Manager ▸ Add*.
- `build/CalcKeys-<ver>.zip`: the `.oxt` plus `install.sh` (Linux: per-user, `--all-users`,
  `--remove`), `install.bat` (Windows, CRLF: per-user, `/allusers`, `/remove`), README, LICENSE.
- The installers do **not** refuse to run while LibreOffice is open: `unopkg` installs into a
  running profile (as the Extension Manager does), and the change takes effect at the next
  start. A blocking check was removed after `tasklist` hung on the Windows test VM; the scripts
  now print a "restart LibreOffice" note instead (Linux: only when `soffice.bin` is running).
- Public listing on extensions.libreoffice.org (O-2), after M3 and M4. Each release = upload
  of the `.oxt` with its compatible LibreOffice versions. Source on GitHub (O-3) before listing.

## 10. Open questions (all resolved 2026-12-17 as proposed)

| # | Question | Proposal |
|---|---|---|
| O-1 | Product name | CalcKeys |
| O-2 | Internal tool only, or public (GPLv3 / MPL-2.0, listed on extensions.libreoffice.org)? | Public, MPL-2.0 (same licence as LibreOffice) |
| O-3 | Local git repo? GitHub? | Local git; GitHub only if O-2 is public |
| O-4 | Ctrl+Q: unbind (does nothing) or leave as Quit? | Unbind; Quit stays in the menu |
| O-5 | Oldest LibreOffice to support | 7.6 (still in Ubuntu 24.04 LTS) |
| O-6 | macOS ⌘ layout | v1.1, if wanted |
| O-7 | Ctrl+Enter / Alt+Enter are swapped between the two programs (Excel: Ctrl+Enter fills the selection, Alt+Enter adds a new line in the cell; Calc is the other way round). These are handled in Calc's cell-editing code, not in the key table. Attempt in v1? | Investigate at M1 (R-1); ship only if it works cleanly |
| O-8 | Ctrl+T / Ctrl+L (Excel: create table): map to *Define Range* (`.uno:DefineDBName`)? | Yes, the nearest Calc function |

### Risks

- **R-1** Keys used during cell editing (Ctrl+Enter, Alt+Enter, F4 inside the edit line) may
  never reach the key table. Fallback: document the difference on the key card.
- **R-2** On some layouts or toolkits, shifted symbol keys arrive as a different key code
  (for example Ctrl+Shift+= as `PLUS_MOD1` rather than `EQUAL_SHIFT_MOD1`). Bind both forms
  and test on Linux (KF6/GTK) and Windows.
- **R-3** *(closed: removal is not used; Ctrl+E and Ctrl+Q are bound to a no-op macro.)* Removing a stock binding from an extension layer (`oor:op="remove"`) must be shown
  to work; otherwise rebind the key to a no-op macro.
- **R-4** The Excel list changes: Microsoft added Ctrl+Shift+V = *Paste Values* in recent
  Microsoft 365 builds. To be confirmed at M0.

---

## Appendix A — Remapping table (draft, Excel column to be confirmed at M0)

Excel column: Microsoft Support, *Keyboard shortcuts in Excel* (Windows). Calc column:
LibreOffice 26.2.7.3 defaults (§4). Kind: **D** = direct `.uno:` binding, **M** = macro,
**—** = no Calc equivalent, left alone.

| Key | Excel | Calc today | CalcKeys binds to | Kind |
|---|---|---|---|---|
| Ctrl+R | Fill right | Align right | `.uno:FillRight` | D |
| Ctrl+E | Flash Fill | Align centre | unbind (no Flash Fill) | — |
| Ctrl+2 / 3 / 4 | Bold / Italic / Underline | Ctrl+2 = line spacing 2; 3, 4 unbound | `.uno:Bold` / `Italic` / `Underline` | D |
| Ctrl+5 | Strikethrough | Line spacing 1.5 | `.uno:Strikeout` | D |
| Ctrl+9 / Ctrl+0 | Hide rows / columns | — | `.uno:HideRow` / `.uno:HideColumn` | D |
| Ctrl+Shift+9 / 0 | Unhide rows / columns | — | `.uno:ShowRow` / `.uno:ShowColumn` | D |
| Ctrl+− (main keyboard) | Delete cells dialog | numpad only | `.uno:DeleteCell` | D |
| Ctrl+Shift+= | Insert cells dialog | numpad only | `.uno:InsertCell` | D |
| Ctrl+Shift+2 | Time format | Scientific | `.uno:NumberFormatTime` | D |
| Ctrl+Shift+6 | Scientific format | General | `.uno:NumberFormatScientific` | D |
| Ctrl+Shift+\` | General format | — | `.uno:NumberFormatStandard` | D |
| Ctrl+Shift+8 | Select current region | numpad Ctrl+* only | `.uno:SelectData` | D |
| Ctrl+A | Region, then sheet | Whole sheet | macro | M |
| Ctrl+F | Find (dialog) | Find toolbar | `.uno:SearchDialog` (O: keep toolbar?) | D |
| Ctrl+G, F5 | Go To | Repeat search / Navigator | `.uno:FocusCellAddress` (Name Box) | D |
| Ctrl+Shift+F, Ctrl+Shift+P | Format Cells, Font tab | Repeat search / superscript | `.uno:FormatCellDialog` | D |
| Ctrl+T, Ctrl+L | Create table | — / Align left | `.uno:DefineDBName` (O-8) | D |
| Ctrl+Alt+V | Paste Special | — | `.uno:PasteSpecial` | D |
| Ctrl+Shift+V | Paste Values (M365, R-4) | Paste Special | `.uno:PasteOnlyValue` | D |
| Ctrl+Q | Quick Analysis | Quit | unbind (O-4) | — |
| Ctrl+F2 | Print preview | Function wizard | `.uno:PrintPreview` | D |
| F4 | Repeat / cycle refs | Cycle refs | macro (F-2) | M |
| Shift+F2 | Insert/edit note | Focus input line | `.uno:InsertAnnotation` | D |
| Shift+F3 | Insert function | Rotate case | `.uno:FunctionDialog` | D |
| F3 | Paste name | — | `.uno:InsertName` | D |
| Ctrl+Shift+F3 | Create names from selection | — | `.uno:CreateNames` | D |
| Shift+F7 | Thesaurus | Auto-spellcheck | `.uno:ThesaurusDialog` | D |
| Shift+F9 | Calculate sheet | Show precedents | `.uno:Calculate` | D |
| Ctrl+Alt+F9 | Full recalculation | — (Ctrl+Shift+F9) | `.uno:CalculateHard` | D |
| F11, Alt+F1 | New chart | Styles / sidebar deck | `.uno:InsertObjectChart` | D |
| Shift+F11 | Insert sheet | Save as template | `.uno:Insert` (Insert Sheet dialog) | D |
| F12 | Save As | Group | `.uno:SaveAs` | D |
| Shift+F12 | Save | Save as template | `.uno:Save` | D |
| Alt+Shift+→ / ← | Group / ungroup | — (F12 / Ctrl+F12) | `.uno:Group` / `.uno:Ungroup` | D |
| Alt+= | AutoSum | — | `.uno:AutoSum` | D |
| Backspace | Clear + edit | Delete Contents dialog | macro (F-2) | M |
| Ctrl+Enter / Alt+Enter | Fill selection / new line | swapped | O-7, R-1 | ? |
| Alt, then letters | Ribbon key tips | — | out of scope | — |
