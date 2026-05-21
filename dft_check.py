import csv
import math

def process(filename):
    with open(filename, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        data = []
        for row in reader:
            if not row or len(row) < 2: continue
            parts = row[0].split(':')
            if len(parts) == 4:
                t_sec = int(parts[0])*3600 + int(parts[1])*60 + int(parts[2]) + int(parts[3])/1000.0
            data.append((t_sec, float(row[1])))
        if not data: return []
        t0 = data[0][0]
        return [(t - t0, v) for t, v in data]

d1 = process('/home/xqw/xqw-file/test-class/x1.csv')
v = [d[1] for d in d1]
avg_v = sum(v)/len(v)
v = [val - avg_v for val in v]
t = [d[0] for d in d1]
N = len(d1)

def do_dft(start, end, steps):
    res = []
    for i in range(steps+1):
        f = start + (end-start)*i/steps
        omega = 2*math.pi*f
        real = sum(v[j] * math.cos(omega * t[j]) for j in range(N))
        imag = sum(v[j] * math.sin(omega * t[j]) for j in range(N))
        mag = math.sqrt(real**2 + imag**2)
        res.append((f, mag))
    res.sort(key=lambda x: x[1], reverse=True)
    return res[:5]

print("Top:", do_dft(0.5, 4.0, 350))
