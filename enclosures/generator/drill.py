import re, sys
def parse_excellon(path):
    tools, holes, cur, x, y, plated = {}, [], None, 0.0, 0.0, None
    unit, digits = 'INCH', (2, 4)
    for line in open(path, encoding='latin-1'):
        line = line.strip()
        if line.startswith(';TYPE='): plated = line.split('=')[1]
        m = re.match(r';FILE_FORMAT=(\d):(\d)', line)
        if m: digits = (int(m.group(1)), int(m.group(2)))
        if line.startswith(('INCH', 'METRIC')): unit = line.split(',')[0]
        m = re.match(r'^T(\d+)F\d+S\d+C([\d.]+)', line)
        if m: tools[int(m.group(1))] = (float(m.group(2)), plated); continue
        m = re.match(r'^T(\d+)$', line)
        if m: cur = int(m.group(1)); continue
        m = re.match(r'^(?:X(-?\d+))?(?:Y(-?\d+))?$', line)
        if m and (m.group(1) or m.group(2)) and cur is not None and cur in tools:
            if m.group(1): x = int(m.group(1)) / 10 ** digits[1]
            if m.group(2): y = int(m.group(2)) / 10 ** digits[1]
            k = 25.4 if unit == 'INCH' else 1.0
            d, pl = tools[cur]
            holes.append((round(x * k, 3), round(y * k, 3), round(d * k, 3), pl))
    return holes
if __name__ == '__main__':
    h = parse_excellon(sys.argv[1])
    big = [p for p in h if p[2] >= float(sys.argv[2] if len(sys.argv) > 2 else 1.5)]
    for p in sorted(big): print(p)
