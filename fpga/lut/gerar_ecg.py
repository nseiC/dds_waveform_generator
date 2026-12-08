"""Gera a tabela ecg_1024x8.mif: ECG sintético estocástico, 1024 amostras x 8 bits.

Implementação própria em Python do modelo dinâmico ECGSYN (McSharry et al., IEEE
TBME, 2003), escrita a partir das rotinas MATLAB ecgsyn.m, rrprocess.m e
derivsecgsyn.m distribuídas pelo PhysioNet (https://physionet.org/content/ecgsyn/1.0.0/).
Não é o executável oficial do ECGSYN: o gerador aleatório (Mersenne Twister do
Python, random.Random(SEED)), a síntese do processo RR (soma de cossenos com fases
aleatórias em k/256 Hz) e a integração (Runge-Kutta de 4.ª ordem com passo fixo)
diferem do código original, de modo que a mesma semente no ECGSYN original não
reproduz esta tabela.

Parâmetros:
  semente 2026; 120 bpm médios, desvio de 3 bpm; razão LF/HF = 0,5, com picos em
  0,1 Hz e 0,25 Hz e desvio de 0,01 Hz; ondas P, Q, R, S e T com os ti, ai e bi
  padrão do ECGSYN, ajustados pela frequência cardíaca; RK4 a 512 Hz durante 40 s;
  escala de -0,4 a 1,2 mV mais ruído uniforme de +/-0,015 mV.

Recorte e quantização:
  dois batimentos, entre a 11.ª e a 13.ª passagem da fase por +/-pi (segmento TP);
  linha de base retirada por uma reta entre as pontas; reamostragem em 1024 pontos
  por interpolação linear; código = 128 + round(127 v / max|v|), limitado a 1..255.

Uso (só biblioteca padrão):  python3 fpga/lut/gerar_ecg.py [arquivo_de_saida]
Sem argumento, grava ecg_1024x8.mif ao lado deste script. A saída é idêntica,
byte a byte, ao ecg_1024x8.mif do repositório (conferido com Python 3.12 e 3.14).
"""
import math, os, random, sys

SEED, HRMEAN, HRSTD, LFHF, ANOISE = 2026, 120.0, 3.0, 0.5, 0.015
BEATS, DEPTH, SFINT, TSIM = 2, 1024, 512, 40.0
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecg_1024x8.mif")
rnd = random.Random(SEED)

# --- processo RR (rrprocess.m): espectro bimodal Mayer (0,1 Hz) + RSA (0,25 Hz)
flo, fhi, flostd, fhistd = 0.1, 0.25, 0.01, 0.01
T = 256.0
comps = []
for k in range(1, int(0.5 * T)):
    f = k / T
    hw = (LFHF * math.exp(-0.5 * ((f - flo) / flostd) ** 2) / math.sqrt(2 * math.pi * flostd ** 2)
          + 1.0 * math.exp(-0.5 * ((f - fhi) / fhistd) ** 2) / math.sqrt(2 * math.pi * fhistd ** 2))
    comps.append((f, math.sqrt(hw), rnd.uniform(0, 2 * math.pi)))
raw = lambda t: sum(a * math.cos(2 * math.pi * f * t + p) for f, a, p in comps)
grid = [raw(i) for i in range(int(T))]
mu = sum(grid) / len(grid); sd = math.sqrt(sum((g - mu) ** 2 for g in grid) / len(grid))
rrmean, rrstd = 60 / HRMEAN, 60 * HRSTD / HRMEAN ** 2
rr_table = [rrmean + (raw(i / SFINT) - mu) * rrstd / sd for i in range(int(TSIM * SFINT) + 2)]

# --- morfologia (ecgsyn.m), com o ajuste pela frequência cardíaca
ti = [math.radians(d) for d in (-70, -15, 0, 15, 100)]
ai = [1.2, -5, 30, -7.5, 0.75]
bi = [0.25, 0.1, 0.1, 0.1, 0.4]
hrfact = math.sqrt(HRMEAN / 60); hrfact2 = math.sqrt(hrfact)
bi = [hrfact * b for b in bi]
ti = [s * t for s, t in zip((hrfact2, hrfact, 1, hrfact, hrfact2), ti)]

def deriv(t, x, y, z):  # derivsecgsyn.m
    a0 = 1 - math.hypot(x, y)
    w0 = 2 * math.pi / rr_table[int(t * SFINT)]
    th = math.atan2(y, x)
    zb = 0.005 * math.sin(2 * math.pi * 0.25 * t)
    dz = -sum(a * math.fmod(th - t0, 2 * math.pi) * math.exp(-0.5 * (math.fmod(th - t0, 2 * math.pi) / b) ** 2)
              for t0, a, b in zip(ti, ai, bi)) - (z - zb)
    return a0 * x - w0 * y, a0 * y + w0 * x, dz

h = 1 / SFINT; s = (-1.0, 0.0, 0.04); t = 0.0
ts, zs, ths = [], [], []
while t < TSIM:  # RK4
    k1 = deriv(t, *s)
    k2 = deriv(t + h/2, *(v + h/2*k for v, k in zip(s, k1)))
    k3 = deriv(t + h/2, *(v + h/2*k for v, k in zip(s, k2)))
    k4 = deriv(t + h, *(v + h*k for v, k in zip(s, k3)))
    s = tuple(v + h/6*(a + 2*b + 2*c + d) for v, a, b, c, d in zip(s, k1, k2, k3, k4))
    t += h; ts.append(t); zs.append(s[2]); ths.append(math.atan2(s[1], s[0]))

zmin, zmax = min(zs[SFINT*5:]), max(zs[SFINT*5:])
zs = [(z - zmin) * 1.6 / (zmax - zmin) - 0.4 + ANOISE * (2 * rnd.random() - 1) for z in zs]  # mV

# --- recorte de BEATS batimentos entre dois pontos do segmento TP (fase = ±π)
wraps = [i for i in range(1, len(ths)) if ths[i - 1] > 2.5 and ths[i] < -2.5]
start = wraps[10]; end = wraps[10 + BEATS]
seg_t, seg_z = ts[start:end + 1], zs[start:end + 1]
rrs = [ts[wraps[10 + j + 1]] - ts[wraps[10 + j]] for j in range(BEATS)]
z0, z1 = seg_z[0], seg_z[-1]
seg_z = [z - (z0 + (z1 - z0) * i / (len(seg_z) - 1)) for i, z in enumerate(seg_z)]  # linha de base em 0 nas pontas
dur = seg_t[-1] - seg_t[0]

def at(tq):  # interpolação linear
    x = (tq - seg_t[0]) * SFINT; i = min(int(x), len(seg_z) - 2); fr = x - i
    return seg_z[i] * (1 - fr) + seg_z[i + 1] * fr
samples = [at(seg_t[0] + dur * k / DEPTH) for k in range(DEPTH)]
scale = 127 / max(abs(v) for v in samples)
codes = [max(1, min(255, math.floor(128 + scale * v + 0.5))) for v in samples]

with open(OUT, "w") as f:
    f.write("-- ECG sintético estocástico, %d amostras x 8 bits (offset binary, linha de base em 128)\n" % DEPTH)
    f.write("-- Modelo ECGSYN (McSharry et al., IEEE TBME 2003; PhysioNet: physionet.org/content/ecgsyn)\n")
    f.write("-- hrmean = %g bpm, hrstd = %g bpm, LF/HF = %g, ruído = %g mV, semente = %d\n" % (HRMEAN, HRSTD, LFHF, ANOISE, SEED))
    f.write("-- %d batimentos por período da LUT; RR = %s s; escala = %.4f mV por código\n" % (BEATS, ", ".join("%.3f" % r for r in rrs), 1/scale))
    f.write("-- Com f = 1 Hz no DDS: %d batimentos/s = %d bpm médios\n\n" % (BEATS, 60 * BEATS))
    f.write("DEPTH = %d;\nWIDTH = 8;\nADDRESS_RADIX = UNS;\nDATA_RADIX = UNS;\n\nCONTENT\nBEGIN\n" % DEPTH)
    for k, c in enumerate(codes): f.write("%d : %d;\n" % (k, c))
    f.write("END;\n")
print("RR:", rrs, "dur:", round(dur, 3), "min/max:", min(codes), max(codes), "scale mV/code:", round(1/scale, 4))
print("pontas:", codes[:3], codes[-3:])
