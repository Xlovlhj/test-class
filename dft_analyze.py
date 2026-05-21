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
d2 = process('/home/xqw/xqw-file/test-class/x2.csv')

def do_dft(data):
    # reduce resolution for speed
    step = max(1, len(data)//500)
    samples = data[::step]
    N = len(samples)
    t_vals = [d[0] for d in samples]
    v_vals = [d[1] for d in samples]
    avg_v = sum(v_vals)/N
    v_vals = [v - avg_v for v in v_vals]
    
    t_max = t_vals[-1]
    
    results = []
    # check frequencies from 0.1 to 3 Hz (since we expected around 1 Hz)
    for f_idx in range(10, 300):
        f = f_idx * 0.01 # 0.1 Hz to 3.0 Hz
        omega = 2 * math.pi * f
        real_part = sum(v_vals[i] * math.cos(omega * t_vals[i]) for i in range(N))
        imag_part = sum(v_vals[i] * math.sin(omega * t_vals[i]) for i in range(N))
        mag = math.sqrt(real_part**2 + imag_part**2)
        results.append((f, mag))
    
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:5]

print("DFT x1:", do_dft(d1))
print("DFT x2:", do_dft(d2))
