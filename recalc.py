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
        return [(t-t0, v/10.0) for t,v in data]  # /10 -> mm

d1 = load('/home/xqw/xqw-file/test-class/x1.csv')
d2 = load('/home/xqw/xqw-file/test-class/x2.csv')

# k in N/mm
k1 = 22.27 / 1000  # = 0.02227 N/mm
k2 = 11.67 / 1000  # = 0.01167 N/mm
m1 = m2 = 0.1  # kg

# DC offsets
avg1 = sum(v for _,v in d1)/len(d1)
avg2 = sum(v for _,v in d2)/len(d2)
print(f"DC x1: {avg1:.3f} mm, DC x2: {avg2:.3f} mm")

# AC coupled
x1_ac = [(t, v-avg1) for t,v in d1]
x2_ac = [(t, v-avg2) for t,v in d2]

# Theoretical frequencies (same as before, k in N/m for ω=sqrt(k/m))
k1_Nm = 22.27; k2_Nm = 11.67
A=0.01; B=-4.561; C=259.89
disc = B*B - 4*A*C
w2_1 = (-B - math.sqrt(disc))/(2*A)
w2_2 = (-B + math.sqrt(disc))/(2*A)
w1_th = math.sqrt(w2_1); w2_th = math.sqrt(w2_2)
f1_th = w1_th/(2*math.pi); f2_th = w2_th/(2*math.pi)
r1_th = (k1_Nm+k2_Nm - m1*w2_1)/k2_Nm
r2_th = (k1_Nm+k2_Nm - m1*w2_2)/k2_Nm
print(f"\n=== Theoretical ===")
print(f"f1={f1_th:.3f} Hz, f2={f2_th:.3f} Hz")
print(f"r1={r1_th:.3f}, r2={r2_th:.3f}")

# Interpolate
dt = 0.05
t_max = min(d1[-1][0], d2[-1][0])
N = int(t_max/dt)+1

def interp(data, t_target):
    for i in range(len(data)-1):
        if data[i][0] <= t_target <= data[i+1][0]:
            frac = (t_target - data[i][0])/(data[i+1][0]-data[i][0])
            return data[i][1] + frac*(data[i+1][1]-data[i][1])
    return None

t_grid = [i*dt for i in range(N)]
x1g = [interp(x1_ac, t) for t in t_grid]
x2g = [interp(x2_ac, t) for t in t_grid]

def central_diff(y, dt):
    n=len(y); d=[0]*n
    for i in range(1,n-1): d[i]=(y[i+1]-y[i-1])/(2*dt)
    d[0]=(y[1]-y[0])/dt; d[-1]=(y[-1]-y[-2])/dt
    return d

v1g = central_diff(x1g, dt)  # mm/s
v2g = central_diff(x2g, dt)
a1g = central_diff(v1g, dt)  # mm/s²
a2g = central_diff(v2g, dt)

print(f"\n=== Kinematics at key times ===")
for ts in [20,40,60]:
    i=int(ts/dt)
    x1v=x1g[i]; x2v=x2g[i]
    v1v=v1g[i]; v2v=v2g[i]
    a1v=a1g[i]; a2v=a2g[i]
    # Convert to m/s² and m/s if needed
    print(f"t={ts}s:")
    print(f"  x1={x1v:.3f} mm, v1={v1v:.3f} mm/s, a1={a1v:.3f} mm/s²")
    print(f"  x2={x2v:.3f} mm, v2={v2v:.3f} mm/s, a2={a2v:.3f} mm/s²")
    # Forces
    F1 = k1 * (x1v + avg1)  # x1v is AC, need absolute for force (relative to equilibrium)
    # Actually spring force uses displacement from equilibrium = x_ac
    # F1 = k1 * x1_ac (since at equilibrium, spring pre-stretch balances gravity)
    F1_ac = k1 * x1v  # N
    F2_ac = k2 * (x2v - x1v)  # N
    print(f"  F1={F1_ac:.5f} N, F2={F2_ac:.5f} N")

# Energy
print(f"\n=== Energy (SI units, Joules) ===")
times_chk = list(range(0,121,10))
E0 = None
for t_chk in times_chk:
    i=int(t_chk/dt)
    if i>=N: continue
    x1v=x1g[i]*1e-3; x2v=x2g[i]*1e-3  # mm->m
    v1v=v1g[i]*1e-3; v2v=v2g[i]*1e-3  # mm/s->m/s
    KE = 0.5*m1*v1v**2 + 0.5*m2*v2v**2
    PE = 0.5*k1_Nm*x1v**2 + 0.5*k2_Nm*(x2v-x1v)**2
    E = KE+PE
    if t_chk==0: E0=E
    ratio = E/E0 if E0 and E0!=0 else 0
    print(f"t={t_chk:3d}s: KE={KE:.6e} J, PE={PE:.6e} J, E={E:.6e} J, E/E0={ratio:.4f}")

# DFT mode shape
def dft_at_freq(data, freq, t_max):
    omega=2*math.pi*freq; real=0; imag=0
    step=max(1,len(data)//500)
    for i in range(0,len(data),step):
        t,v=data[i]
        if t>t_max: break
        real+=v*math.cos(omega*t); imag+=v*math.sin(omega*t)
    return math.sqrt(real**2+imag**2), math.atan2(imag,real)

mag1_f1,ph1_f1=dft_at_freq(x1_ac,0.992,120)
mag1_f2,ph1_f2=dft_at_freq(x1_ac,1.987,120)
mag2_f1,ph2_f1=dft_at_freq(x2_ac,0.992,120)
mag2_f2,ph2_f2=dft_at_freq(x2_ac,1.987,120)
print(f"\n=== Mode shapes ===")
print(f"Mode1: |X2/X1|={mag2_f1/mag1_f1:.3f}, phase diff={ph2_f1-ph1_f1:.3f} rad")
print(f"Mode2: |X2/X1|={mag2_f2/mag1_f2:.3f}, phase diff={ph2_f2-ph1_f2:.3f} rad")

# Damping
def find_peaks(data):
    pks=[]
    for i in range(2,len(data)-2):
        if data[i][1]>data[i-1][1] and data[i][1]>data[i-2][1] and data[i][1]>data[i+1][1] and data[i][1]>data[i+2][1]:
            pks.append(data[i])
    return pks

def find_valleys(data):
    vs=[]
    for i in range(2,len(data)-2):
        if data[i][1]<data[i-1][1] and data[i][1]<data[i-2][1] and data[i][1]<data[i+1][1] and data[i][1]<data[i+2][1]:
            vs.append(data[i])
    return vs

p1=find_peaks(x1_ac); v1=find_valleys(x1_ac)
amps=[]
for pk in p1:
    best_v,best_dt=None,999
    for vl in v1:
        dt=abs(pk[0]-vl[0])
        if dt<best_dt: best_dt=dt; best_v=vl
    if best_v and best_dt<1.0: amps.append((pk[0],abs(pk[1]-best_v[1])/2))

# Linear regression on ln(amp)
sx=0;sy=0;sxx=0;sxy=0;n=0
for t,a in amps:
    if a<=0: continue
    y=math.log(a); sx+=t; sy+=y; sxx+=t*t; sxy+=t*y; n+=1
decay = -(n*sxy-sx*sy)/(n*sxx-sx*sx)
zeta = decay/(2*math.pi*0.992)  # using measured f1
print(f"\n=== Damping ===")
print(f"Decay rate: {decay:.6f} s^-1, n_peaks={n}")
print(f"zeta = {zeta:.6f}")

# Also compute max amplitudes for initial conditions
max_x1_ac = max(abs(v) for _,v in x1_ac)
max_x2_ac = max(abs(v) for _,v in x2_ac)
print(f"\nMax |x1_ac|={max_x1_ac:.3f} mm, Max |x2_ac|={max_x2_ac:.3f} mm")

