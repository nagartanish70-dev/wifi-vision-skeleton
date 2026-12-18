"""Load optional local profiles without shipping anyone's Wi-Fi identifiers."""
import json
import os
import sys
from pathlib import Path
from local_profiles import ROOT, HISTORY, references
from chair import key_for
from radio import WifiReader


def launch(argv):
    args = [sys.executable, '-B', str(Path(__file__).with_name('vision.py'))]
    if not any(x in argv for x in ('--demo', '--diagnose', '--help', '-h', '--csi-file')):
        interface = argv[argv.index('--interface') + 1] if '--interface' in argv and argv[-1] != '--interface' else None
        link = key_for(WifiReader(interface).read().key)
        if '--stairs-trial' not in argv:
            for stamp in references(HISTORY, link):
                args.extend(['--stairs-trial', str(HISTORY / f'stairs-{stamp}.json')])
        if '--stairs-trial' not in args + argv:
            for option, pattern, limit in [
                ('--room-trial', 'room-test-new-position.json', 1),
                ('--chair-pattern', 'chair-pattern-*.json', 1),
                ('--chair-empty', 'chair-empty-*.json', 1),
                ('--chair-pairs', 'chair-pairs-*.json', 1),
                ('--hand-trial', 'hand-*.json', 2),
            ]:
                if option in argv:
                    continue
                usable = []
                for path in sorted(ROOT.glob(pattern), reverse=True):
                    try:
                        data = json.loads(path.read_text())
                        if isinstance(data, dict) and data.get('link') == link:
                            usable.append(path)
                    except (OSError, ValueError):
                        continue
                    if len(usable) == limit:
                        break
                for path in reversed(usable):
                    args.extend([option, str(path)])
        if '--event-log' not in argv:
            args.extend(['--event-log', str(ROOT / 'wifi-disturbances.csv')])
        if '--variation-ceiling' not in argv:
            args.extend(['--variation-ceiling', '2.25'])
    os.execv(sys.executable, args + argv)


if __name__ == '__main__':
    launch(sys.argv[1:])
