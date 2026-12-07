from collections import defaultdict
import os

C = lambda s: complex(*map(int, s.split(',')))
rows = {}

def elim(a, b, p):
    if abs(f := a[p]) > 1e-9:
        for k in b: a[k] -= f * b[k]

input = open(os.path.dirname(os.path.realpath(__file__)) + '/day7_input.txt')
for line in input:
    match line.split():
        case a, _, 'at', xy:
            r = {a: 1, '': C(xy)}
        case a, _, d, 'from', b:
            r = {a: 1, b: -1, '': C(d)}
        case a, _, 'between', b, _, c:
            r = {a: 2, b: -1, c: -1, '': 0j}

    row = defaultdict(float, r)
    for p, pr in rows.items(): elim(row, pr, p)

    if p := next((k for k in row if k and abs(row[k]) > 1e-9), 0):
        c = row[p]
        for k in row: row[k] /= c
        for o in rows.values(): elim(o, row, p)
        rows[p] = row

print(rows['SHOVEL'][''], rows['X'][''])