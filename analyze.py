import csv
import math

def process(filename):
    with open(filename, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        data = []
        for row in reader:
            if not row or len(row) < 2: continue
            t_str = row[0]
            val = float(row[1])
            parts = t_str.split(':')
            t_sec, msec = 0, 0
            if len(parts) == 4:
                t_sec = int(parts[0])*3600 + int(parts[1])*60 + int(parts[2]) + int(parts[3])/1000.0
            data.append((t_sec, val))
        
        if not data: return []
        t0 = data[0][0]
        return [(t - t0, v) for t, v in data]

d1 = process('/home/xqw/xqw-file/test-class/x1.csv')
d2 = process('/home/xqw/xqw-file/test-class/x2.csv')

def find_peaks(data):
    peaks = []
    # simple moving average for smoothing might be needed, but let's try raw
    for i in range(1, len(data)-1):
        if data[i][1] > data[i-1][1] and data[i][1] > data[i+1][1]:
            peaks.append(data[i])
    return peaks

p1 = find_peaks(d1)
p2 = find_peaks(d2)

print(f"x1 points: {len(d1)}, max_t: {d1[-1][0]:.2f}s, peaks: {len(p1)}")
print(f"x2 points: {len(d2)}, max_t: {d2[-1][0]:.2f}s, peaks: {len(p2)}")

# Estimate main frequency by average peak distance (assuming dominantly 1st mode over time)
if len(p1) > 1:
    avg_T1 = (p1[-1][0] - p1[0][0]) / (len(p1) - 1)
    print(f"x1 estimated main T: {avg_T1:.3f} s, f: {1/avg_T1:.3f} Hz, omega: {2*math.pi/avg_T1:.3f} rad/s")
if len(p2) > 1:
    avg_T2 = (p2[-1][0] - p2[0][0]) / (len(p2) - 1)
    print(f"x2 estimated main T: {avg_T2:.3f} s, f: {1/avg_T2:.3f} Hz, omega: {2*math.pi/avg_T2:.3f} rad/s")
