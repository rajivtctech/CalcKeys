"""Real key presses against a Calc document (called from test_keys.py)."""
from __future__ import annotations

import time

import uno
from com.sun.star.awt import KeyEvent
from com.sun.star.beans import PropertyValue

K = lambda n: uno.getConstantByName(f"com.sun.star.awt.Key.{n}")  # noqa: E731
SHIFT, MOD1, MOD2 = 1, 2, 4


class Keys:
    def __init__(self, ctx, frame):
        self.robot = ctx.ServiceManager.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
        self.frame = frame

    def press(self, code: int, mods: int = 0, char: str = "\0") -> None:
        self.frame.ComponentWindow.setFocus()
        ev = KeyEvent()
        ev.KeyCode, ev.Modifiers = code, mods
        if char != "\0":  # Windows' bundled Python will not convert NUL to a UNO char
            ev.KeyChar = char
        ev.Source = self.frame.ComponentWindow
        self.robot.keyPress(ev)
        self.robot.keyRelease(ev)
        self.robot.processEventsToIdle()
        time.sleep(0.15)

    def type(self, text: str) -> None:
        for ch in text:
            code = K(ch.upper()) if ch.isalpha() else K("NUM" + ch) if ch.isdigit() else 0
            if ch == "=":
                code = K("EQUAL")
            self.press(code, 0, ch)


def run(ctx, check) -> None:
    print("Key test (XToolkitRobot key presses):")
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    hidden = PropertyValue(Name="Hidden", Value=False)
    doc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, (hidden,))
    ctrl = doc.CurrentController
    sheet = ctrl.ActiveSheet
    kb = Keys(ctx, ctrl.Frame)
    cell = sheet.getCellRangeByName
    sel = lambda a: ctrl.select(cell(a))  # noqa: E731
    addr = lambda: doc.CurrentSelection.AbsoluteName  # noqa: E731

    # Ctrl+R — fill right
    cell("A1").Value = 5
    sel("A1:C1")
    kb.press(K("R"), MOD1)
    check(cell("C1").Value == 5, f"Ctrl+R fills right (C1 = {cell('C1').Value})")

    # Ctrl+9 — hide row
    sel("A5")
    kb.press(K("NUM9"), MOD1)
    check(not sheet.Rows.getByIndex(4).IsVisible, "Ctrl+9 hides row 5")
    sel("A4:A6")
    kb.press(K("NUM9"), MOD1 | SHIFT)
    check(sheet.Rows.getByIndex(4).IsVisible, "Ctrl+Shift+9 unhides row 5")

    # Ctrl+A — region first, then whole sheet
    for a in ("A10", "B10", "A11", "B11"):
        cell(a).Value = 1
    sel("A10")
    kb.press(K("A"), MOD1)
    check(addr().endswith("$A$10:$B$11"), f"Ctrl+A 1st press selects region ({addr()})")
    kb.press(K("A"), MOD1)
    check(addr().endswith("$AMJ$1048576") or "1048576" in addr() or "16384" in addr()
          or ":$XFD$" in addr(), f"Ctrl+A 2nd press selects sheet ({addr()})")

    # Backspace — clear and enter edit mode; typing replaces content
    cell("D3").String = "old"
    sel("D3")
    kb.press(K("BACKSPACE"))
    check(cell("D3").String == "", f"Backspace clears D3 (now {cell('D3').String!r})")
    kb.type("new")
    kb.press(K("RETURN"))
    check(cell("D3").String == "new", f"Backspace then typing edits D3 ({cell('D3').String!r})")
    kb.press(K("Z"), MOD1)  # undo typing
    kb.press(K("Z"), MOD1)  # undo clear
    check(cell("D3").String == "old", f"Ctrl+Z undoes Backspace ({cell('D3').String!r})")

    # Backspace while editing must still delete one character
    sel("E3")
    kb.type("abc")
    kb.press(K("BACKSPACE"))
    kb.press(K("RETURN"))
    check(cell("E3").String == "ab", f"Backspace in edit mode deletes a character ({cell('E3').String!r})")

    # Ctrl+A while editing selects the cell's text (typing then replaces it)
    sel("H3")
    kb.type("abc")
    kb.press(K("A"), MOD1)
    kb.type("x")
    kb.press(K("RETURN"))
    check(cell("H3").String == "x", f"Ctrl+A in edit mode selects the text ({cell('H3').String!r})")

    # F4 while editing a formula: cycle reference type
    sel("F3")
    kb.type("=A1")
    kb.press(K("F4"))
    kb.press(K("RETURN"))
    check(cell("F3").Formula == "=$A$1", f"F4 in edit mode makes $A$1 ({cell('F3').Formula})")

    # F4 outside edit mode: repeat last action (bold)
    sel("G3")
    kb.press(K("B"), MOD1)
    sel("G4")
    kb.press(K("F4"))
    check(cell("G4").CharWeight > 100, f"F4 repeats Bold on G4 (weight {cell('G4').CharWeight})")

    # Ctrl+Q must not quit
    kb.press(K("Q"), MOD1)
    try:
        alive = doc.CurrentController is not None
    except Exception:
        alive = False
    check(alive, "Ctrl+Q does not quit")

    doc.setModified(False)
    doc.close(True)
