#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec python3 -B vision.py --stairs-trial ../history/stairs-1797452181664374464.json --stairs-trial ../history/stairs-1797452962610714660.json --stairs-trial ../history/stairs-1797453092045855047.json --room-trial ../room-test-new-position.json --chair-pattern ../chair-pattern-1797447903.json --chair-empty ../chair-empty-1797448233.json --chair-pairs ../chair-pairs-1797449485.json --hand-trial ../hand-1797450138.json --hand-trial ../hand-1797450266.json --event-log ../wifi-disturbances.csv --variation-ceiling 2.25 "$@"
