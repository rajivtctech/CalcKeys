#!/bin/sh
# CalcKeys installer for Linux — Excel-style shortcuts for LibreOffice Calc.
#
#   sh install.sh            install for you (no admin rights needed)
#   sh install.sh --remove   remove it again
#   sudo sh install.sh --all-users   install for every user on this PC
#
# You can also just double-click CalcKeys-*.oxt, or use
# Tools > Extension Manager > Add in LibreOffice.
set -e

EXT_ID="in.co.tctech.calckeys"
HERE=$(cd "$(dirname "$0")" && pwd)
OXT=$(ls "$HERE"/CalcKeys-*.oxt 2>/dev/null | sort -V | tail -n 1)

UNOPKG=$(command -v unopkg 2>/dev/null || true)
for c in /usr/lib/libreoffice/program/unopkg /opt/libreoffice*/program/unopkg \
         /usr/lib64/libreoffice/program/unopkg; do
    [ -z "$UNOPKG" ] && [ -x "$c" ] && UNOPKG=$c
done
if [ -z "$UNOPKG" ]; then
    echo "LibreOffice's 'unopkg' tool was not found. Is LibreOffice installed?"
    echo "Flatpak/Snap LibreOffice: open LibreOffice, then Tools > Extension Manager > Add,"
    echo "and choose $OXT"
    exit 1
fi

RESTART_NOTE=""
if pgrep -u "$(id -u)" -x 'soffice.bin' >/dev/null 2>&1; then
    RESTART_NOTE="LibreOffice is open: close every LibreOffice window and start it again."
fi

SCOPE=""
case "$1" in
    --all-users) SCOPE="--shared"; ACTION=add ;;
    --remove)    ACTION=remove ;;
    --remove-all-users) SCOPE="--shared"; ACTION=remove ;;
    ""|--user)   ACTION=add ;;
    *) sed -n '2,10p' "$0"; exit 2 ;;
esac

if [ "$ACTION" = add ]; then
    [ -n "$OXT" ] || { echo "CalcKeys-*.oxt not found next to this script."; exit 1; }
    echo "Installing $(basename "$OXT") ..."
    "$UNOPKG" add $SCOPE --force --suppress-license "$OXT"
    echo "Done. Start LibreOffice Calc: Excel shortcuts are now active."
    if [ -n "$RESTART_NOTE" ]; then echo "$RESTART_NOTE"; fi
else
    echo "Removing CalcKeys ..."
    "$UNOPKG" remove $SCOPE "$EXT_ID"
    echo "Done. Calc has its own shortcuts back."
    if [ -n "$RESTART_NOTE" ]; then echo "$RESTART_NOTE"; fi
fi
