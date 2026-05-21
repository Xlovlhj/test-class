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

# Remove DC
avg1 = sum(v for _,v in d1)/len(d1)
avg2 = sum(v for _,v in d2)/len(d2)
print(f"DC x1: {avg1:.2f}, DC x2: {avg2:.2f}")

x1_ac = [(t, v-avg1) for t,v in d1]
x2_ac = [(t, v-avg2) for t,v in d2]

# Interpolate to uniform grid for velocity/accel calculation
dt = 0.05  # 50ms
t_min = 0
t_max = min(d1[-1][0], d2[-1][0])
N = int(t_max/dt) + 1

def interp(data, t_target):
    for i in range(len(data)-1):
        if data[i][0] <= t_target <= data[i+1][0]:
            frac = (t_target - data[i][0])/(data[i+1][0]-data[i][0])
            return data[i][1] + frac*(data[i+1][1]-data[i][1])
    return None

t_grid = [i*dt for i in range(N)]
x1_grid = [interp(x1_ac, t) for t in t_grid]
x2_grid = [interp(x2_ac, t) for t in t_grid]

# Velocity by central difference
def central_diff(y, dt):
    n = len(y)
    dydt = [0]*n
    for i in range(1, n-1):
        dydt[i] = (y[i+1] - y[i-1])/(2*dt)
    dydt[0] = (y[1]-y[0])/dt
    dydt[-1] = (y[-1]-y[-2])/dt
    return dydt

v1_grid = central_diff(x1_grid, dt)
v2_grid = central_diff(x2_grid, dt)
a1_grid = central_diff(v1_grid, dt)
a2_grid = central_diff(v2_grid, dt)

# Values at 20, 40, 60s
for t_target in [20, 40, 60]:
    i = int(t_target/dt)
    if i < N:
        print(f"\n=== t={t_target}s ===")
        print(f"x1_ac={x1_grid[i]:.2f}, v1={v1_grid[i]:.2f}, a1={a1_grid[i]:.2f}")
        print(f"x2_ac={x2_grid[i]:.2f}, v2={v2_grid[i]:.2f}, a2={a2_grid[i]:.2f}")

# Mode shape analysis using DFT at the two peak frequencies
# Narrow-band filtering around f1=0.99Hz and f2=1.99Hz
def dft_at_freq(data, freq, t_max):
    """Compute DFT magnitude and phase at a specific frequency"""
    omega = 2*math.pi*freq
    real = 0; imag = 0
    # subsample for speed
    step = max(1, len(data)//500)
    for i in range(0, len(data), step):
        t, v = data[i]
        if t > t_max: break
        real += v * math.cos(omega*t)
        imag += v * math.sin(omega*t)
    mag = math.sqrt(real**2 + imag**2)
    phase = math.atan2(imag, real)
    return mag, phase

# Use AC-coupled data
mag1_f1, ph1_f1 = dft_at_freq(x1_ac, 0.99, 120)
mag1_f2, ph1_f2 = dft_at_freq(x1_ac, 1.99, 120)
mag2_f1, ph2_f1 = dft_at_freq(x2_ac, 0.99, 120)
mag2_f2, ph2_f2 = dft_at_freq(x2_ac, 1.99, 120)

print(f"\n=== Mode Shape Analysis ===")
print(f"Mode 1 (0.99 Hz): x1 mag={mag1_f1:.2f}, x2 mag={mag2_f1:.2f}, ratio x2/x1={mag2_f1/mag1_f1:.3f}")
print(f"  Phase diff: {ph2_f1-ph1_f1:.3f} rad")
print(f"Mode 2 (1.99 Hz): x1 mag={mag1_f2:.2f}, x2 mag={mag2_f2:.2f}, ratio x2/x1={mag2_f2/mag1_f2:.3f}")
print(f"  Phase diff: {ph2_f2-ph1_f2:.3f} rad")

# Energy conservation check
# E = 0.5*m1*v1^2 + 0.5*m2*v2^2 + 0.5*k1*x1^2 + 0.5*k2*(x2-x1)^2
# But x is in sensor units, need scaling. Let's just check relative constancy.
# Compute total "normalized energy" at intervals
print(f"\n=== Energy Check (normalized, sensor units) ===")
m1=m2=0.1
# We'll report relative energy; actual scaling unknown
times_to_check = list(range(0, 121, 10))
for t_chk in times_to_check:
    i = int(t_chk/dt)
    if i >= N: continue
    x1v = x1_grid[i]
    x2v = x2_grid[i]
    v1v = v1_grid[i]
    v2v = v2_grid[i]
    # kinetic (need scale factor for x)
    # potential in terms of spring stretch
    # Spring 1 stretch = x1, Spring 2 stretch = x2 - x1
    # E = 0.5*m1*v1^2 + 0.5*m2*v2^2 + 0.5*k1*x1^2 + 0.5*k2*(x2-x1)^2
    # Since x is not in meters, just show relative
    ke = 0.5*m1*v1v**2 + 0.5*m2*v2v**2
    pe = 0.5*22.27*x1v**2 + 0.5*11.67*(x2v-x1v)**2
    total = ke + pe
    if t_chk == 0:
        E0 = total
    if t_chk <= 120:
        ratio = total/E0 if E0 != 0 else 0
        print(f"t={t_chk:3d}s: KE={ke:.2e}, PE={pe:.2e}, Total={total:.2e}, E/E0={ratio:.4f}")

# Peak amplitude over time for damping envelope
print(f"\n=== Amplitude Decay (x1, first 30 peak pairs) ===")
from collections import defaultdict

def find_all_peaks(data):
    peaks = []
    for i in range(2, len(data)-2):
        if data[i][1] > data[i-1][1] and data[i][1] > data[i-2][1] and data[i][1] > data[i+1][1] and data[i][1] > data[i+2][1]:
            peaks.append(data[i])
    return peaks

p1_all = find_all_peaks(x1_ac)
for i, (t, a) in enumerate(p1_all[:30]):
    print(f"  Peak {i+1}: t={t:.2f}s, amp={a:.1f}")

