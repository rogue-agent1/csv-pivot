#!/usr/bin/env python3
"""csv_pivot - CSV pivot table generator."""
import argparse, csv, sys, json
from collections import defaultdict

def pivot(rows, row_key, col_key, value_key, agg='sum'):
    table = defaultdict(lambda: defaultdict(list))
    cols = set()
    for row in rows:
        rk, ck, v = row[row_key], row[col_key], row[value_key]
        try: v = float(v)
        except ValueError: pass
        table[rk][ck].append(v)
        cols.add(ck)
    agg_fns = {'sum': sum, 'count': len, 'avg': lambda x: sum(x)/len(x) if x else 0,
               'min': min, 'max': max}
    fn = agg_fns.get(agg, sum)
    cols = sorted(cols)
    result = []
    for rk in sorted(table.keys()):
        r = {row_key: rk}
        for ck in cols:
            vals = table[rk][ck]
            r[ck] = fn(vals) if vals else 0
        result.append(r)
    return result, cols

def main():
    p = argparse.ArgumentParser(description="CSV pivot table")
    p.add_argument("file", help="CSV file")
    p.add_argument("-r", "--row", required=True, help="Row key column")
    p.add_argument("-c", "--col", required=True, help="Column key column")
    p.add_argument("-v", "--value", required=True, help="Value column")
    p.add_argument("-a", "--agg", choices=["sum","count","avg","min","max"], default="sum")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    with open(args.file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    result, cols = pivot(rows, args.row, args.col, args.value, args.agg)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        header = [args.row] + cols
        print(','.join(header))
        for r in result:
            print(','.join(str(r.get(h, 0)) for h in header))

if __name__ == "__main__":
    main()
