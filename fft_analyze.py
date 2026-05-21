import csv
import math
import numpy as np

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

def do_fft(data):
    # Resample to common uniform grid since original is irregular
    t_vals = [d[0] for d in data]
    v_vals = [d[1] for d in data]
    t_min, t_max = t_vals[0], t_vals[-1]
    N = 2000
    t_uniform = np.linspace(t_min, t_max, N)
    v_uniform = np.interp(t_uniform, t_vals, v_vals)
    # remove DC
    v_uniform -= np.mean(v_uniform)
    
    dt = (t_max - t_min)/N
    freqs = np.fft.rfftfreq(N, dt)
    fft_vals = np.abs(np.fft.rfft(v_uniform))
    
    # get top 2 peaks
    indices = np.argsort(fft_vals)[-5:]
    # sort by freq
    return [(freqs[i], fft_vals[i]) for i in indices]

print("FFT x1 top freqs:", do_fft(d1))
print("FFT x2 top freqs:", do_fft(d2))
