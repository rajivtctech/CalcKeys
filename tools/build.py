#!/usr/bin/env python3
"""Build CalcKeys.oxt from mapping.tsv and src/.

    python3 tools/build.py            -> build/CalcKeys-<version>.oxt
"""
from __future__ import annotations

import csv
import io
import pathlib
import shutil
import zipfile
from xml.sax.saxutils import escape

VERSION = "0.1.0"
EXT_ID = "in.co.tctech.calckeys"
MODULE = "com.sun.star.sheet.SpreadsheetDocument"
LIB = "CalcKeys"
BASIC_MODULE = "Keys"
MIN_LO = "7.6"

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"


def read_mapping() -> list[dict]:
    rows = []
    with open(ROOT / "mapping.tsv", newline="", encoding="utf-8") as fh:
        lines = [l for l in fh if l.strip() and not l.startswith("#")]
    for rec in csv.reader(lines, delimiter="\t"):
        key, target, show, excel, before = rec
        rows.append(dict(key=key, target=target, show=show, excel=excel, before=before))
    keys = [r["key"] for r in rows]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise SystemExit(f"duplicate keys in mapping.tsv: {sorted(dup)}")
    return rows


def command_url(target: str) -> str:
    if target.startswith(".uno:"):
        return target
    if target.startswith("macro:"):
        sub = target[len("macro:"):]
        return (f"vnd.sun.star.script:{LIB}.{BASIC_MODULE}.{sub}"
                "?language=Basic&location=application")
    raise SystemExit(f"bad target {target!r}")


def accelerators_xcu(rows: list[dict]) -> str:
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<oor:component-data xmlns:oor="http://openoffice.org/2001/registry"'
        ' xmlns:xs="http://www.w3.org/2001/XMLSchema"'
        ' oor:name="Accelerators" oor:package="org.openoffice.Office">',
        ' <node oor:name="PrimaryKeys">',
        '  <node oor:name="Modules">',
        f'   <node oor:name="{MODULE}">',
    ]
    for r in rows:
        out += [
            f'    <node oor:name="{r["key"]}" oor:op="replace">',
            '     <prop oor:name="Command">',
            f'      <value xml:lang="en-US">{escape(command_url(r["target"]))}</value>',
            '     </prop>',
            '    </node>',
        ]
    out += ['   </node>', '  </node>', ' </node>', '</oor:component-data>', '']
    return "\n".join(out)


def basic_files() -> dict[str, str]:
    code = (ROOT / "src/basic/Keys.bas").read_text(encoding="utf-8")
    xba = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<!DOCTYPE script:module PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "module.dtd">\n'
           f'<script:module xmlns:script="http://openoffice.org/2000/script" script:name="{BASIC_MODULE}"'
           f' script:language="StarBasic">{escape(code)}</script:module>\n')
    script_xlb = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                  '<!DOCTYPE library:library PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "library.dtd">\n'
                  f'<library:library xmlns:library="http://openoffice.org/2000/library" library:name="{LIB}"'
                  ' library:readonly="true" library:passwordprotected="false">\n'
                  f' <library:element library:name="{BASIC_MODULE}"/>\n'
                  '</library:library>\n')
    dialog_xlb = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                  '<!DOCTYPE library:library PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "library.dtd">\n'
                  f'<library:library xmlns:library="http://openoffice.org/2000/library" library:name="{LIB}"'
                  ' library:readonly="true" library:passwordprotected="false"/>\n')
    return {f"basic/{LIB}/{BASIC_MODULE}.xba": xba,
            f"basic/{LIB}/script.xlb": script_xlb,
            f"basic/{LIB}/dialog.xlb": dialog_xlb}


MANIFEST = f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Accelerators.xcu"/>
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.basic-library" manifest:full-path="basic/{LIB}/"/>
</manifest:manifest>
"""

DESCRIPTION = f"""<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:xlink="http://www.w3.org/1999/xlink"
             xmlns:lo="http://libreoffice.org/extensions/description/2011">
 <identifier value="{EXT_ID}"/>
 <version value="{VERSION}"/>
 <dependencies>
  <lo:LibreOffice-minimal-version value="{MIN_LO}" lo:name="LibreOffice {MIN_LO}"/>
 </dependencies>
 <publisher>
  <name xlink:href="https://tctech.co.in" lang="en">T&amp;C Technology</name>
 </publisher>
 <display-name>
  <name lang="en">CalcKeys — Excel-style shortcuts for Calc</name>
 </display-name>
 <extension-description>
  <src xlink:href="description/description-en.txt" lang="en"/>
 </extension-description>
</description>
"""

DESC_TEXT = """CalcKeys makes LibreOffice Calc respond to the Windows keyboard shortcuts that
Microsoft Excel users already know: Ctrl+R fills right, Ctrl+9 hides rows, F12 is
Save As, Alt+= is AutoSum, Ctrl+Shift+V pastes values, and more. Only Calc is
changed; Writer, Impress and Draw keep their own shortcuts. Shortcuts you set
yourself in Tools > Customize > Keyboard still take priority.

Disable or remove CalcKeys in Tools > Extension Manager to get Calc's own
shortcuts back. Excel is a trademark of Microsoft Corporation; CalcKeys is not
affiliated with Microsoft.
"""


def build() -> pathlib.Path:
    rows = read_mapping()
    BUILD.mkdir(exist_ok=True)
    oxt = BUILD / f"CalcKeys-{VERSION}.oxt"
    files = {
        "META-INF/manifest.xml": MANIFEST,
        "description.xml": DESCRIPTION,
        "description/description-en.txt": DESC_TEXT,
        "Accelerators.xcu": accelerators_xcu(rows),
        "LICENSE": (ROOT / "LICENSE").read_text(encoding="utf-8"),
        **basic_files(),
    }
    with zipfile.ZipFile(oxt, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(name, text)
    # keep a copy of the generated xcu for review / diffing
    (BUILD / "Accelerators.xcu").write_text(files["Accelerators.xcu"], encoding="utf-8")
    print(f"{oxt}  ({len(rows)} key bindings)")
    return oxt


def dist(oxt: pathlib.Path) -> pathlib.Path:
    """Release zip: the .oxt, both installers, README and LICENSE."""
    out = BUILD / f"CalcKeys-{VERSION}.zip"
    top = f"CalcKeys-{VERSION}/"
    readme = (ROOT / "install/README.txt").read_text(encoding="utf-8")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(oxt, top + oxt.name)
        info = zipfile.ZipInfo(top + "install.sh")
        info.external_attr = 0o100755 << 16
        z.writestr(info, (ROOT / "install/install.sh").read_text(encoding="utf-8"))
        bat = (ROOT / "install/install.bat").read_text(encoding="utf-8")
        z.writestr(top + "install.bat", bat.replace("\r\n", "\n").replace("\n", "\r\n"))
        z.writestr(top + "README.txt", readme.replace("\r\n", "\n").replace("\n", "\r\n"))
        z.write(ROOT / "LICENSE", top + "LICENSE.txt")
    print(out)
    return out


if __name__ == "__main__":
    dist(build())
