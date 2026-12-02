import csv, io, sys, glob
def load_pnp(path):
    txt = open(path, encoding='latin-1').read().splitlines()
    i = next(k for k, l in enumerate(txt) if l.startswith('"Designator"'))
    return list(csv.DictReader(io.StringIO('\n'.join(txt[i:]))))
if __name__ == '__main__':
    rows = load_pnp(sys.argv[1])
    import re
    for r in rows:
        d = r['Designator']
        if re.match(r'^(J|P|SW|BUTTON|LED|U\d|BAT|X\d|A\d|H\d|MH|FID)', d) and not d.startswith('Fid'):
            print(f"{d:8s} {r['Layer']:11s} x={float(r['Center-X(mm)']):8.2f} y={float(r['Center-Y(mm)']):7.2f} rot={r['Rotation']:>4s} {r['Footprint'][:28]:28s} {r['Comment'][:22]:22s} {r['Description'][:50]}")
