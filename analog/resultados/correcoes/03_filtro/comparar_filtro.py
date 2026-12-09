"""Resposta em frequência do filtro: bancada (lock-in sobre o ensaio do osklink) x LTspice.

Uso: python3 comparar_filtro.py ensaio.txt respfreqfiltro.txt
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/nicholas/Documentos/GitHub/osklink")
sys.path.insert(0, "/home/nicholas/Documentos/GitHub/dds_waveform_generator/docs")
import bode  # noqa: E402  lock-in (osklink)
import gerar_figuras_tcc as tcc  # noqa: E402  estilo das figuras do TCC
from gerar_figuras_tcc import plt, ticker, INK, ACCENT, GRAY, GRID, LARGURA, num, virgula  # noqa: E402

LINHA = re.compile(rb"^([0-9.eE+-]+)\t\(([0-9.eE+-]+)dB,([0-9.eE+-]+)")


def ler_ltspice(caminho):
    """Exportação .ac do LTspice (Freq., V(n001) em dB e graus)."""
    f, db, fase = [], [], []
    for linha in open(caminho, "rb"):
        m = LINHA.match(linha)
        if m:
            f.append(float(m[1])); db.append(float(m[2])); fase.append(float(m[3]))
    return np.array(f), np.array(db), np.degrees(np.unwrap(np.radians(fase)))


def main(ensaio, spice):
    med = bode.bode(bode.read_ensaio(ensaio))
    fm = np.array([r["f"] for r in med])
    dbm = np.array([r["mag_db"] for r in med])
    fsm = np.array([r["phase_deg"] for r in med])
    fs, dbs, fss = ler_ltspice(spice)
    # LTspice nas frequências medidas (interpolação em log f)
    dbi = np.interp(np.log10(fm), np.log10(fs), dbs)
    fsi = np.interp(np.log10(fm), np.log10(fs), fss)
    fsm -= 360 * np.round((fsm - fsi) / 360)

    print(f"{'f (Hz)':>10} {'med dB':>8} {'sim dB':>8} {'Δ dB':>7} {'med °':>8} {'sim °':>8} {'Δ °':>7} {'fit2':>6}")
    for r, a, b, c, d in zip(med, dbm, dbi, fsm, fsi):
        print(f"{r['f']:10.1f} {a:8.3f} {b:8.3f} {a - b:7.3f} {c:8.2f} {d:8.2f} {c - d:7.2f} {r['fit2']:6.4f}")
    def f3db(f, db):
        i = np.flatnonzero(db < -3)[0]
        return 10 ** np.interp(-3, [db[i], db[i - 1]], np.log10([f[i], f[i - 1]]))
    print(f"-3 dB: medido {f3db(fm, dbm) / 1e3:.1f} kHz, LTspice {f3db(fs, dbs) / 1e3:.1f} kHz")
    print(f"-90°: medido {10 ** np.interp(90, -fsm, np.log10(fm)) / 1e3:.1f} kHz, "
          f"LTspice {10 ** np.interp(90, -fss, np.log10(fs)) / 1e3:.1f} kHz")

    faixa = (fs >= fm[0] / 1.1) & (fs <= fm[-1] * 1.1)
    fs, dbs, fss = fs[faixa], dbs[faixa], fss[faixa]
    tcc.estilo()
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(LARGURA, 5.2), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 3, 2], "hspace": 0.12})
    for ax, ys, ym, rot in ((a, dbs, dbm, "ganho (dB)"), (b, fss, fsm, "fase (°)")):
        ax.semilogx(fs, ys, color=GRAY, lw=1.2, label="simulação (LTspice)")
        ax.semilogx(fm, ym, "o", color=ACCENT, ms=3.5, label="medido (lock-in)")
        ax.set_ylabel(rot)
        ax.grid(color=GRID, lw=0.4, which="both")
        virgula(ax, "y")
    a.legend(loc="lower left", frameon=False)
    c.axhline(0, color=INK, lw=0.6)
    c.semilogx(fm, dbm - dbi, "o-", color=ACCENT, ms=3, lw=0.8, label="ganho (dB)")
    c2 = c.twinx()
    c2.semilogx(fm, fsm - fsi, "s--", color=tcc.TEAL, ms=3, lw=0.8, label="fase (°)")
    c.set_ylabel("Δ ganho (dB)", color=ACCENT)
    c2.set_ylabel("Δ fase (°)", color=tcc.TEAL)
    c.grid(color=GRID, lw=0.4, which="both")
    c.set_xlabel("frequência (Hz)")
    c.set_xlim(fm[0] / 1.1, fm[-1] * 1.1)
    virgula(c); virgula(c2, "y")
    c.xaxis.set_major_formatter(ticker.FuncFormatter(num))
    h1, l1 = c.get_legend_handles_labels(); h2, l2 = c2.get_legend_handles_labels()
    c.legend(h1 + h2, ["medido − simulado: " + l for l in l1 + l2], loc="upper center", frameon=False, ncol=2,
             bbox_to_anchor=(0.5, -0.42))
    out = Path(ensaio).with_name("filtro_medido_x_ltspice")
    fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight")
    fig.savefig(out.with_suffix(".png"), bbox_inches="tight", dpi=200)
    with open(out.with_suffix(".csv"), "w") as fh:
        fh.write("f_Hz,med_dB,sim_dB,dif_dB,med_fase,sim_fase,dif_fase\n")
        for row in zip(fm, dbm, dbi, dbm - dbi, fsm, fsi, fsm - fsi):
            fh.write(",".join(f"{x:.6g}" for x in row) + "\n")
    print("Salvo:", out.with_suffix(".pdf"), out.with_suffix(".png"), out.with_suffix(".csv"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
