"""Find the newest complete reference set on one radio link."""
import json
from pathlib import Path
from route_match import Route

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / 'history'


def references(folder=HISTORY, link=None):
    groups = {}
    for path in sorted(folder.glob('stairs-*.json'), reverse=True):
        stamp = path.stem.removeprefix('stairs-')
        if not stamp.isdigit():
            continue
        try:
            item = json.loads(path.read_text())
            if item['baseline'] < 8 or (link is not None and item['link'] != link):
                continue
            route = Route(item)
            groups.setdefault(route.link, []).append(stamp)
        except (ValueError, TypeError, KeyError, IndexError, OSError):
            continue
    return next((list(reversed(v[:3])) for v in groups.values() if len(v) >= 2), [])


def required_references():
    ids = references()
    if not ids:
        raise SystemExit('Record at least two complete stair references on one link with stairs.py first.')
    return ids
