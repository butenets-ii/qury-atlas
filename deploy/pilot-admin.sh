#!/bin/sh
# Run as root from a private terminal. No URLs in logs or process arguments.
set -eu
unit=qury-atlas-pilot.service
[ "$(id -u)" = 0 ] || { echo 'An authorized service operator is required' >&2; exit 1; }
systemctl is-active --quiet "$unit"
case "$#" in
  1) [ "$1" = issue ] || exit 2
     set -- atlas.py --issue ;;
  2) [ "$1" = backup ] || exit 2
     case "$2" in ''|*[!0-9a-zA-Z_-]*) exit 2 ;; esac
     set -- storage.py backup "/var/lib/qury-atlas-pilot/backup-$2.sqlite3" ;;
  *) echo 'Usage: pilot-admin.sh issue | backup UNIQUE_LABEL' >&2; exit 2 ;;
esac
exec systemd-run --quiet --wait --pipe --collect \
  -p "Requisite=$unit" -p "After=$unit" \
  -p DynamicUser=yes -p User=qury-atlas-pilot \
  -p StateDirectory=qury-atlas-pilot -p StateDirectoryMode=0700 \
  -p WorkingDirectory=/opt/qury-atlas-pilot \
  -p EnvironmentFile=/etc/qury-atlas-pilot/runtime.env \
  -p 'Environment=ATLAS_DATA=/var/lib/qury-atlas-pilot ATLAS_PORT=18861 ATLAS_PILOT=1' \
  -p 'UnsetEnvironment=ATLAS_CONNECTIONS PYTHONPATH PYTHONHOME' \
  -p UMask=0077 -p PrivateNetwork=yes -p ProtectHome=yes -p NoNewPrivileges=yes \
  /usr/bin/python3 -E -s -B "$@"
