import csv, math

def load(fname):
    with open(fname) as f:
        data = []
        for row in csv.reader(f):
            if not row or len(row)<2: continue
            if row[0]=='time': continue
            parts = row[0].split(':')
            if len(parts)==4:
                t = int(parts[0])*3600+int(parts[1])*60+int(parts[2])+int(parts[3])/1000.0
            data.append((t, float(row[1])))
        t0 = data[0][0]
        return [(t-t0, v) for t,v in data]

d1 = load('/home/xqw/xqw-file/test-class/x1.csv')
d2 = load('/home/xqw/xqw-file/test-class/x2.csv')

# Align time - d2 starts earlier, find common start
t1_start = d1[0][0]
t2_start = d2[0][0]
offset = t2_start - t1_start
print(f"d1 start: {t1_start:.3f}s, d2 start: {t2_start:.3f}s, offset: {offset:.3f}s")

# Interpolate to common time grid
t_min = max(t1_start, t2_start)
t_max = min(d1[-1][0], d2[-1][0])
print(f"Common range: {t_min:.3f} to {t_max:.3f}, duration: {t_max-t_min:.3f}s")

# Get raw values at key times
def get_val(data, target_t):
    """linear interpolation"""
    for i in range(len(data)-1):
        if data[i][0] <= target_t <= data[i+1][0]:
            frac = (target_t - data[i][0]) / (data[i+1][0] - data[i][0])
            return data[i][1] + frac * (data[i+1][1] - data[i][1])
    return None

# Find peaks for amplitude decay -> damping
def find_peaks(data):
    peaks = []
    for i in range(2, len(data)-2):
        if data[i][1] > data[i-1][1] and data[i][1] > data[i-2][1] and data[i][1] > data[i+1][1] and data[i][1] > data[i+2][1]:
            peaks.append(data[i])
    return peaks

def find_valleys(data):
    valleys = []
    for i in range(2, len(data)-2):
        if data[i][1] < data[i-1][1] and data[i][1] < data[i-2][1] and data[i][1] < data[i+1][1] and data[i][1] < data[i+2][1]:
            valleys.append(data[i])
    return valleys

p1 = find_peaks(d1)
v1 = find_valleys(d1)
p2 = find_peaks(d2)
v2 = find_valleys(d2)

# Get envelope amplitudes using peak-to-valley
def get_amplitudes(peaks, valleys):
    amps = []
    for pk in peaks:
        # find nearest valley
        best_v = None
        best_dt = 999
        for vl in valleys:
            dt = abs(pk[0] - vl[0])
            if dt < best_dt:
                best_dt = dt
                best_v = vl
        if best_v and best_dt < 1.0:
            amps.append((pk[0], abs(pk[1] - best_v[1])/2))
    return amps

amp1 = get_amplitudes(p1, v1)
amp2 = get_amplitudes(p2, v2)

# Log-decrement method for damping
def estimate_damping(amps):
    if len(amps) < 10: return None
    # fit log(amp) = -zeta*wn*t + log(A0)
    n = len(amps)
    sx=0; sy=0; sxx=0; sxy=0
    for t,a in amps:
        if a <= 0: continue
        y = math.log(a)
        sx += t; sy += y; sxx += t*t; sxy += t*y
    N = len(amps)
    denom = N*sxx - sx*sx
    if abs(denom) < 1e-12: return None
    slope = (N*sxy - sx*sy)/denom
    return -slope  # decay rate

decay1 = estimate_damping(amp1)
decay2 = estimate_damping(amp2)
print(f"Decay rate x1: {decay1}")
print(f"Decay rate x2: {decay2}")

# Assuming measured freq ~0.99 Hz -> wn ~ 6.22 rad/s
# zeta = decay/wn
if decay1:
    zeta1 = decay1 / 6.22
    print(f"Estimated zeta x1: {zeta1:.5f}")
if decay2:
    zeta2 = decay2 / 6.22
    print(f"Estimated zeta x2: {zeta2:.5f}")

# Get values at 20, 40, 60 seconds relative to d1 start
for label, t_target in [("20s", 20), ("40s", 40), ("60s", 60)]:
    v1_t = get_val(d1, t_target)
    v2_t_offset = get_val(d2, t_target + offset) if t_target + offset <= d2[-1][0] else None
    print(f"t={label}: x1={v1_t}, x2={v2_t_offset}")

# Mode shape: ratio of amplitudes at each frequency
# For 1st mode (~0.99Hz), find amplitude ratio x2/x1
# For 2nd mode (~1.99Hz), find amplitude ratio x2/x1

