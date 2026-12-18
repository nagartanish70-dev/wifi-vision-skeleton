"""Local records of the evidence that started an RF disturbance."""

from collections import deque
import csv
from datetime import datetime, timezone
from io import StringIO


COLUMNS = (
    'timestamp_utc', 'sensor', 'profile', 'trigger', 'signal', 'signal_unit',
    'variation_peak', 'variation_threshold', 'shift_peak', 'shift_threshold',
)


class DisturbanceLog:
    def __init__(self, path=None):
        self.path = path
        self.recent = deque(maxlen=100)
        self.error = None
        if self.path is not None:
            self._append(None)

    def record(self, evidence):
        entry = {'timestamp_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'), **evidence}
        self.recent.append(entry)
        if self.path is not None:
            self._append(entry)

    def _append(self, entry):
        try:
            with self.path.open('a', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, fieldnames=COLUMNS)
                if stream.tell() == 0:
                    writer.writeheader()
                if entry is not None:
                    writer.writerow(entry)
            self.error = None
        except OSError as error:
            self.error = f'Could not save the disturbance log: {error.strerror}'

    def csv_data(self):
        if self.path is not None and self.error is None:
            try:
                return self.path.read_bytes()
            except FileNotFoundError:
                pass
            except OSError as error:
                self.error = f'Could not read the disturbance log: {error.strerror}'
        output = StringIO(newline='')
        writer = csv.DictWriter(output, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(self.recent)
        return output.getvalue().encode('utf-8')
