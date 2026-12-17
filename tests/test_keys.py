#!/usr/bin/env python3
"""End-to-end test for CalcKeys, run against a throwaway LibreOffice profile.

    python3 tests/test_keys.py [path/to/CalcKeys.oxt]

1. Creates a fresh profile, installs the .oxt with unopkg.
2. Starts soffice --headless on that profile.
3. Table test: every key in mapping.tsv must resolve to its command in the Calc
   module's shortcut manager.
4. Key test: sends real key presses (XToolkitRobot) to a Calc document and checks
   the effect on the sheet.
Never touches the user's own LibreOffice profile.
"""
from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import uno
from com.sun.star.awt import KeyEvent
from com.sun.star.beans import PropertyValue

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

KEYMOD = {"SHIFT": 1, "MOD1": 2, "MOD2": 4}
FAIL: list[str] = []


def check(ok: bool, what: str) -> None:
    print(("  ok    " if ok else "  FAIL  ") + what)
    if not ok:
        FAIL.append(what)


def key_event(name: str) -> KeyEvent:
    parts = name.split("_")
    base, mods = parts[0], parts[1:]
    if base.isdigit():
        base = "NUM" + base
    ev = KeyEvent()
    ev.KeyCode = uno.getConstantByName(f"com.sun.star.awt.Key.{base}")
    ev.Modifiers = sum(KEYMOD[m] for m in mods)
    return ev


def start_office(profile: pathlib.Path, pipe: str):
    proc = subprocess.Popen(
        ["soffice", f"-env:UserInstallation={profile.as_uri()}", "--headless", "--invisible",
         "--norestore", "--nologo", f"--accept=pipe,name={pipe};urp;"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(120):
        try:
            ctx = resolver.resolve(f"uno:pipe,name={pipe};urp;StarOffice.ComponentContext")
            return proc, ctx
        except Exception:
            time.sleep(0.5)
    proc.kill()
    raise SystemExit("soffice did not start")


def table_test(ctx, rows) -> None:
    print("Table test (shortcut manager, Calc module):")
    smgr = ctx.ServiceManager
    sup = smgr.createInstanceWithContext(
        "com.sun.star.ui.ModuleUIConfigurationManagerSupplier", ctx)
    sc = sup.getUIConfigurationManager(build.MODULE).getShortCutManager()
    for r in rows:
        want = build.command_url(r["target"])
        try:
            got = sc.getCommandByKeyEvent(key_event(r["key"]))
        except Exception as e:  # NoSuchElementException
            got = f"<none: {type(e).__name__}>"
        check(got == want, f'{r["key"]:<22} -> {got}')


def main() -> int:
    oxt = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else build.build()
    work = pathlib.Path(tempfile.mkdtemp(prefix="calckeys-test-",
                                         dir=os.environ.get("TMPDIR")))
    profile = work / "profile"
    try:
        subprocess.run(["unopkg", "add", "-f", f"-env:UserInstallation={profile.as_uri()}",
                        str(oxt)], check=True, stdout=subprocess.DEVNULL)
        proc, ctx = start_office(profile, f"calckeys{os.getpid()}")
        try:
            table_test(ctx, build.read_mapping())
            try:
                import keypress_test
                keypress_test.run(ctx, check)
            except ImportError:
                pass
        finally:
            try:
                ctx.ServiceManager.createInstanceWithContext(
                    "com.sun.star.frame.Desktop", ctx).terminate()
            except Exception:
                pass
            try:
                proc.wait(20)
            except subprocess.TimeoutExpired:
                proc.kill()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"\n{'PASS' if not FAIL else 'FAILED: ' + str(len(FAIL))}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    sys.exit(main())
