"""Create the private chair baseline from four seated/standing pairs."""
from time import monotonic, sleep
from chair import key_for, train, train_change
from local_profiles import ROOT
from radio import WifiReader
from recordings import save_new


def main():
    path = ROOT / 'chair-test.json'
    if path.exists():
        raise SystemExit('Baseline already exists. Move it to a private backup before recalibrating.')
    reader = WifiReader()
    link = reader.read().key
    print('Get seated. Follow each prompt and hold the pose until the next one.', flush=True)
    sleep(5)
    start = monotonic()
    rows = []
    phase = -1
    while monotonic() - start < 72:
        current = int((monotonic() - start) // 9)
        if current != phase:
            phase = current
            print('STAND' if phase % 2 else 'SIT', flush=True)
        sample = reader.read()
        if sample.key != link:
            raise SystemExit('Wi-Fi changed during measurement. Repeat on one link.')
        values = [sample.instant_signal, sample.average_signal, sample.beacon_signal]
        if None in values:
            raise SystemExit('This adapter must report instant, driver and beacon signals.')
        rows.append([round(monotonic()-start,3), *values])
        sleep(.25)
    record = dict(link=key_for(link), samples=rows)
    if train(rows)[0] is None and train_change(rows)[0] is None:
        backup = save_new(ROOT/'history'/'unvalidated-chair.json',record)
        raise SystemExit(f'Patterns overlapped. Kept the trial at {backup} without activating it.')
    print('Saved', save_new(path,record))


if __name__ == '__main__':
    main()
