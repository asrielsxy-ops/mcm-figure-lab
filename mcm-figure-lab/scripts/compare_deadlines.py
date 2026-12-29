"""Compare right-continuous step CDFs on their common grid of event times."""
from decimal import Decimal as D, InvalidOperation
import csv
import json
import sys


def compare(rows):
    previous = None
    signed = D(0)
    for i, row in enumerate(rows, 2):
        try:
            t, p, q = (D(str(row[key])) for key in ('time', 'base', 'alternative'))
        except (InvalidOperation, KeyError) as exc:
            raise ValueError(f'invalid input on row {i}') from exc
        if not all(x.is_finite() for x in (t, p, q)) or not (0 <= p <= 1 and 0 <= q <= 1):
            raise ValueError(f'nonfinite time or invalid CDF at row {i}')
        if previous is None:
            if t != 0:
                raise ValueError('start at time 0')
        else:
            t0, p0, q0 = previous
            if t <= t0 or p < p0 or q < q0:
                raise ValueError(f'time must increase and CDFs must not fall at row {i}')
            signed += (t-t0)*(q0-p0)
        previous = t, p, q
    if previous is None or previous[0] <= 0:
        raise ValueError('at least two different times required')
    gain = (q-p)*100
    return {'cutoff': str(t), 'mean_time_saved': str(signed),
            'deadline_gain_pp': str(gain), 'opposite_signs': signed*gain < 0}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: compare_deadlines.py paired.csv')
    with open(sys.argv[1], encoding='utf-8-sig', newline='') as fp:
        print(json.dumps(compare(csv.DictReader(fp)), indent=2))
