REM CalcKeys — Excel-style keyboard shortcuts for LibreOffice Calc
REM Macros for keys whose Excel behaviour depends on context.
REM Copyright (c) 2026 Rajiv Tyagi, T&C Technology. MPL-2.0.
Option Explicit

Dim bStatusEnabled As Boolean

REM Bound to keys that have no Calc equivalent (Ctrl+E, Ctrl+Q): do nothing.
Sub NoOp
End Sub

Private Sub RunCommand(sCmd As String)
	Dim oHelper As Object
	oHelper = createUnoService("com.sun.star.frame.DispatchHelper")
	oHelper.executeDispatch(ThisComponent.CurrentController.Frame, sCmd, "", 0, Array())
End Sub

REM True while a cell is being edited (in the cell or the input line).
REM There is no API for this, so it uses command states: Format > Character
REM (.uno:FontDialog) and Superscript are disabled on a selected cell and
REM enabled while editing (checked on LibreOffice 26.2, see tests/).
Function IsEditing() As Boolean
	IsEditing = IsCommandEnabled(".uno:FontDialog") And IsCommandEnabled(".uno:SuperScript")
End Function

Function IsCommandEnabled(sCmd As String) As Boolean
	Dim oURL As New com.sun.star.util.URL
	Dim oDisp As Object, oListener As Object
	oURL.Complete = sCmd
	createUnoService("com.sun.star.util.URLTransformer").parseStrict(oURL)
	oDisp = ThisComponent.CurrentController.Frame.queryDispatch(oURL, "", 0)
	If IsNull(oDisp) Then
		IsCommandEnabled = False
		Exit Function
	End If
	bStatusEnabled = False
	oListener = CreateUnoListener("CalcKeysStatus_", "com.sun.star.frame.XStatusListener")
	oDisp.addStatusListener(oListener, oURL)   ' fires statusChanged at once
	oDisp.removeStatusListener(oListener, oURL)
	IsCommandEnabled = bStatusEnabled
End Function

Sub CalcKeysStatus_statusChanged(oEvent As Object)
	bStatusEnabled = oEvent.IsEnabled
End Sub

Sub CalcKeysStatus_disposing(oEvent As Object)
End Sub

REM Backspace on a selected cell: clear its contents (formats kept) and start editing.
REM Both steps are ordinary commands, so Ctrl+Z undoes the clear.
Sub ClearAndEdit
	RunCommand(".uno:ClearContents")
	RunCommand(".uno:SetInputMode")
End Sub

REM Ctrl+A: first press selects the data region around the active cell,
REM the next press (or a press on an isolated cell) selects the whole sheet.
Sub SelectRegionOrAll
	Dim oCtrl As Object, oSel As Object, oSheet As Object, oCur As Object
	Dim a As Object, r As Object
	If IsEditing() Then
		RunCommand(".uno:SelectAll")   ' select the text being edited
		Exit Sub
	End If
	oCtrl = ThisComponent.CurrentController
	oSel = ThisComponent.CurrentSelection
	If Not HasUnoInterfaces(oSel, "com.sun.star.sheet.XCellRangeAddressable") Then
		RunCommand(".uno:SelectAll")
		Exit Sub
	End If
	oSheet = oCtrl.ActiveSheet
	a = oSel.getRangeAddress()
	oCur = oSheet.createCursorByRange(oSheet.getCellByPosition(a.StartColumn, a.StartRow))
	oCur.collapseToCurrentRegion()
	r = oCur.getRangeAddress()
	If (r.StartColumn = r.EndColumn And r.StartRow = r.EndRow) Or _
	   (r.StartColumn = a.StartColumn And r.StartRow = a.StartRow And _
	    r.EndColumn = a.EndColumn And r.EndRow = a.EndRow) Then
		RunCommand(".uno:SelectAll")
	Else
		oCtrl.select(oSheet.getCellRangeByPosition(r.StartColumn, r.StartRow, r.EndColumn, r.EndRow))
	End If
End Sub

REM F4: while editing, cycle the reference at the cursor ($A$1 / A$1 / $A1 / A1),
REM as both Excel and Calc do; otherwise repeat the last action, as Excel does.
Sub F4RepeatOrToggle
	If IsEditing() Then
		RunCommand(".uno:ToggleRelative")
	Else
		RunCommand(".uno:Repeat")
	End If
End Sub
