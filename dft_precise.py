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

# exact peak around 1Hz
step = max(1, len(d1)//1000)
samples = d1[::step]
N = len(samples)
t = [d[0] for d in samples]
v = [d[1] for d in samples]
avg_v = sum(v)/N
v = [val - avg_v for val in v]

def get_peak(start, end, steps):
    best_f, best_mag = 0, 0
    for i in range(steps+1):
        f = start + (end - start) * i / steps
        omega = 2 * math.pi * f
        real = sum(v[j] * math.cos(omega * t[j]) for j in range(N))
        imag = sum(v[j] * math.sin(omega * t[j]) for j in range(N))
        mag = math.sqrt(real**2 + imag**2)
        if mag > best_mag:
            best_mag = mag
            best_f = f
    return best_f, best_mag

p1 = get_peak(0.9, 1.1, 200)
p2 = get_peak(1.9, 2.2, 300)
print(f"Precise f1: {p1[0]:.4f} Hz, mag: {p1[1]:.1f}")
print(f"Precise f2: {p2[0]:.4f} Hz, mag: {p2[1]:.1f}")
