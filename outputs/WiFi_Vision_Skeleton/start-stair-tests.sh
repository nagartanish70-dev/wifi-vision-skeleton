#!/bin/bash
# Start both dashboards together after a reboot. Ctrl+C closes both.
set -eu
cd "$(dirname "$0")"
device=$(python3 -B -c 'from chair_lab import Reader; print(Reader().radio.selected)')
./start-room.sh "$@" &
pc=$!
phone=''
cleanup() {
    if [[ -n "$phone" ]]; then kill -TERM "$phone" 2>/dev/null || true; fi
    kill -TERM "$pc" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 0' INT TERM
for i in {1..40}; do
    kill -0 "$pc" || exit 1
    if python3 -B -c 'import phone_view; phone_view.snapshot()' 2>/dev/null; then
        echo "Open this private link on your phone while connected to the same Wi-Fi"
        python3 -B phone_view.py "$device" &
        phone=$!
        wait -n "$pc" "$phone"
        exit
    fi
    sleep .25
done
echo "Stair monitor unavailable. Check the Wi-Fi link." >&2
exit 1
