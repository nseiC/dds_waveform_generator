"""Gera as figuras do texto do TCC em overleaf/figuras/.

Desenha as figuras de fundamentação e de sistema (diagrama de blocos do DDS, roda de fase,
retenção de ordem zero e filtro, sistema completo, hierarquia do VHDL, multiplexador de saída,
LUTs e filtro), as da simulação da placa analógica, a partir da exportação do LTspice em
analog/simulation/resultados/TCC_correto.txt, e as da bancada, a partir das capturas do
osciloscópio em analog/resultados (outubro) e analog/resultados/correcoes (8 e 9 dez. 2026, com a
resposta medida do filtro comparada à simulação .ac em analog/simulation/resultados/filtro_ac.txt),
em PDF vetorial, no mesmo estilo das figuras dos testbenches. Copia para lá as figuras dos testbenches,
as fotos e as telas do osciloscópio.

Uso (precisa de numpy e matplotlib):  python3 docs/gerar_figuras_tcc.py
As figuras dos testbenches saem de fpga/testbenches/gerar_figuras.py; rode-o antes se mudarem.
"""

from __future__ import annotations

import math
import re
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import patches, ticker  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "overleaf" / "figuras"
SPICE = ROOT / "analog" / "simulation" / "resultados"  # exportações do LTspice (TCC_correto.txt)
BANCADA = ROOT / "analog" / "resultados"  # capturas do osciloscópio (CSV, PNG e SET)

INK = "#12233A"
ACCENT = "#E8711A"
TEAL = "#12807A"
GRAY = "#8A96A6"
GRID = "#D5DDE5"
LIGHT = "#F3F6F9"
LARGURA = 6.3  # 16 cm

# figuras dos testbenches usadas no texto
TESTBENCHES = [
    "tb_LUT_tabelas", "tb_LUT_latencia",
    "tb_dds_core_formas", "tb_dds_core_latencia", "tb_vjtag_dr", "tb_cmd_sync", "tb_jtag_control",
    "tb_system_visao_geral", "tb_system_detalhes", "tb_DDS_pll", "tb_DDS_saida",
    # blocos menores (Apêndice B)
    "tb_word_adder", "tb_phase_register", "tb_truncator", "tb_out_mux", "tb_output_register",
    "tb_reset_sync", "tb_control_registers",
]
# visões RTL do Quartus (prints em fpga/testbenches/rtl), uma por entidade
RTL = ["DDS", "dds_core", "phase_accumulator", "frequency_translator", "word_adder", "phase_register",
       "truncator", "LUT", "out_mux", "output_register", "reset_sync", "cmd_sync", "control_registers_1",
       "control_registers_2", "jtag_control", "vjtag_dr"]
# fotos da bancada (analog/figuras) -> nome no TCC
FOTOS = {"PCB.jpeg": "placa.jpeg", "Setup.jpeg": "bancada.jpeg", "Output .jpeg": "medicao.jpeg",
         "PCB_esquematico.png": "pcb_esquematico.png", "PCB_layout.png": "pcb_layout.png", "PCB_3D.png": "pcb_3d.png",
         "LTspice_esquematico.png": "ltspice_esquematico.png"}


def estilo() -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.linewidth": 0.7,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "text.color": INK,
        "pdf.fonttype": 42,
    })


def num(v: float, _pos=None) -> str:
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v))}"
    return f"{v:.6g}".replace(".", ",")


def db_txt(v: float, casas: int = 1) -> str:
    """Nível em dB com vírgula decimal e sinal de menos tipográfico: -45.3 -> '−45,3'."""
    return f"{v:.{casas}f}".replace(".", ",").replace("-", "−")


def virgula(ax, eixos: str = "xy") -> None:
    if "x" in eixos:
        ax.xaxis.set_major_formatter(ticker.FuncFormatter(num))
    if "y" in eixos:
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(num))


def salvar(fig, nome: str) -> None:
    fig.savefig(OUT / f"{nome}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    plt.close(fig)
    print(f"  figuras/{nome}.pdf")


def caixa(ax, x, y, w, h, texto, cor=INK, fundo="white", fs=8.5, lw=1.0, estilo="round,pad=0.02,rounding_size=0.06"):
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle=estilo, facecolor=fundo, edgecolor=cor, lw=lw))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.25)


def seta(ax, x0, y0, x1, y1, texto=None, cor=INK, lw=1.0, dy=0.06, fs=7.5, ha="center"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops={"arrowstyle": "-|>", "color": cor, "lw": lw, "shrinkA": 0, "shrinkB": 0,
                            "mutation_scale": 9})
    if texto:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, texto, ha=ha, va="bottom", fontsize=fs, color=INK)


def eixo_vazio(fig_w, fig_h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------------------
# fundamentação
# ---------------------------------------------------------------------------

def fig_dds_blocos():
    """Arquitetura clássica do DDS, com o sinal em cada ponto."""
    fig, ax = eixo_vazio(LARGURA, 2.55, (0, 16), (-0.2, 6.2))
    w, h, y = 2.3, 1.5, 3.4
    xs = [1.1, 3.95, 6.8, 9.65, 12.5]
    nomes = ["Acumulador\nde fase\n($N$ bits)", "Truncamento\n($P$ bits)", "LUT\n(fase →\namplitude)",
             "DAC\n($D$ bits)", "Filtro\npassa-baixas"]
    for x, n in zip(xs, nomes):
        caixa(ax, x, y, w, h, n, fs=8)
    seta(ax, 0.1, y + h / 2, xs[0], y + h / 2, "$M$", dy=0.08)
    rot = ["$N$", "$P$", "$D$", ""]
    for i in range(4):
        seta(ax, xs[i] + w, y + h / 2, xs[i + 1], y + h / 2, rot[i], dy=0.08)
    seta(ax, xs[4] + w, y + h / 2, 15.95, y + h / 2, "$s(t)$", dy=0.08)
    # clock
    ax.text(xs[0] + w / 2, y + h + 0.55, "$f_{clk}$", ha="center", va="bottom", fontsize=8)
    seta(ax, xs[0] + w / 2, y + h + 0.55, xs[0] + w / 2, y + h)
    # miniaturas do sinal em cada ponto
    k = np.arange(48)
    m = 2 ** 32 // 13
    fase = (k * m) % 2 ** 32
    end = fase >> 28                                   # P = 4 bits, para ser visível
    amostra = np.round(127 * np.sin(2 * np.pi * end / 16))
    t = np.linspace(0, 48, 600)
    suave = 127 * np.sin(2 * np.pi * (t * m / 2 ** 32) - np.pi / 16)
    mini = [(k, fase / 2 ** 32, "o"), (k, end / 16, "s"), (k, amostra / 127, "o"),
            (np.repeat(k, 2)[1:], np.repeat(amostra / 127, 2)[:-1], "-"), (t, suave / 127, "-")]
    for x, (xx, yy, tipo) in zip(xs, mini):
        a = fig.add_axes([0, 0, 0, 0])
        bb = ax.transData.transform([(x, 0.25), (x + w, 2.95)])
        inv = fig.transFigure.inverted().transform(bb)
        a.set_position([inv[0][0], inv[0][1], inv[1][0] - inv[0][0], inv[1][1] - inv[0][1]])
        if tipo == "o":
            a.plot(xx, yy, ".", color=ACCENT, ms=2.2)
        elif tipo == "s":
            a.step(xx, yy, where="post", color=ACCENT, lw=0.8)
        else:
            a.plot(xx, yy, color=ACCENT, lw=0.9)
        a.set_xticks([])
        a.set_yticks([])
        for s in a.spines.values():
            s.set_color(GRID)
    legs = ["fase", "endereço", "amostras", "degraus", "sinal"]
    for x, l in zip(xs, legs):
        ax.text(x + w / 2, -0.15, l, ha="center", va="top", fontsize=7.5, color=GRAY)
    salvar(fig, "dds_blocos")


def fig_roda_fase():
    """Roda de fase de 8 bits com LUT de 16 posições, M = 40, e as amostras resultantes."""
    n_bits, p_bits, m = 8, 4, 40
    full, bins = 2 ** n_bits, 2 ** p_bits
    fig = plt.figure(figsize=(LARGURA, 2.95))
    a = fig.add_axes([0.0, 0.1, 0.36, 0.88])
    b = fig.add_axes([0.45, 0.3, 0.54, 0.66])
    a.set_aspect("equal")
    a.axis("off")
    r = 1.0
    a.add_patch(patches.Circle((0, 0), r, fill=False, color=GRAY, lw=0.8))
    for i in range(bins):
        ang = np.pi / 2 - 2 * np.pi * i / bins
        a.plot(r * np.cos(ang), r * np.sin(ang), ".", color=INK, ms=3)
        a.text(1.17 * r * np.cos(ang), 1.17 * r * np.sin(ang), str(i), ha="center", va="center", fontsize=6.5,
               color=GRAY)
    ph = [(k * m) % full for k in range(7)]
    for k, p in enumerate(ph):
        ang = np.pi / 2 - 2 * np.pi * p / full
        a.annotate("", xy=(0.86 * np.cos(ang), 0.86 * np.sin(ang)), xytext=(0, 0),
                   arrowprops={"arrowstyle": "-|>", "color": ACCENT if k else INK, "lw": 0.9,
                               "alpha": 0.35 + 0.65 * k / 6, "mutation_scale": 7})
        a.text(0.66 * np.cos(ang), 0.66 * np.sin(ang), f"{k}", fontsize=6.5, ha="center", va="center",
               color=INK, bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4})
    a.set_xlim(-1.35, 1.35)
    a.set_ylim(-1.35, 1.35)
    a.text(0, -1.33, f"$N={n_bits}$, $P={p_bits}$, $M={m}$", ha="center", va="top", fontsize=8)
    kk = np.arange(20)
    fase = (kk * m) % full
    end = fase >> (n_bits - p_bits)
    amostra = np.sin(2 * np.pi * end / bins)
    t = np.linspace(0, 19, 500)
    b.plot(t, np.sin(2 * np.pi * t * m / full), color=GRAY, lw=0.8, ls="--", label="seno ideal")
    b.step(kk, amostra, where="post", color=INK, lw=0.9, label="saída da LUT (retida)")
    b.plot(kk, amostra, "o", color=ACCENT, ms=3, label="amostras")
    b.set_xlabel("clock $k$")
    b.set_ylabel("amplitude")
    b.set_xlim(0, 19)
    b.set_ylim(-1.25, 1.25)
    b.grid(color=GRID, lw=0.4)
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, frameon=False, fontsize=7.5)
    virgula(b)
    salvar(fig, "roda_fase")


def fig_espectros():
    """(a) espectro das amostras de um DDS de 32/10/8 bits; (b) imagens na saída do DAC (ZOH) e filtro.

    Antiga Figura 3 (espectros.pdf). Saiu do texto depois da defesa: o painel (a) foi retirado e o
    (b) virou fig_zoh_filtro. Fica aqui como referência; main() não a chama mais."""
    f_clk, n_acc, p_bits, d_bits = 10e6, 32, 10, 8
    f_out = 1_234_567
    m = int(f_out * 2 ** n_acc // f_clk)
    n = 2 ** 16
    k = np.arange(n, dtype=np.int64)
    fase = (k * m) % 2 ** n_acc
    end = fase >> (n_acc - p_bits)
    lut = np.round(128 + 127 * np.sin(2 * np.pi * np.arange(2 ** p_bits) / 2 ** p_bits))
    x = lut[end] - 128
    win = np.blackman(n)
    spec = np.abs(np.fft.rfft(x * win))
    spec_db = 20 * np.log10(spec / spec.max() + 1e-12)
    f = np.fft.rfftfreq(n, 1 / f_clk)
    carrier = np.argmax(spec)
    mask = np.ones_like(spec, dtype=bool)
    mask[max(carrier - 12, 0):carrier + 13] = False
    mask[:8] = False
    sfdr = -spec_db[mask].max()

    fig, (a, b) = plt.subplots(2, 1, figsize=(LARGURA, 5.0), gridspec_kw={"hspace": 0.55})
    a.plot(f / 1e6, spec_db, color=INK, lw=0.5)
    a.axhline(-6.02 * p_bits, color=ACCENT, ls="--", lw=0.8)
    a.text(4.98, -6.02 * p_bits + 1.5, f"−6,02$P$ = −{num(round(6.02 * p_bits, 1))} dBc", color=ACCENT,
           ha="right", va="bottom", fontsize=7.5)
    a.axhline(-sfdr, color=TEAL, ls=":", lw=0.9)
    a.text(0.05, -sfdr + 1.5, f"maior espúrio: −{num(round(sfdr, 1))} dBc", color=TEAL, ha="left",
           va="bottom", fontsize=7.5)
    a.set_xlim(0, 5)
    a.set_ylim(-120, 5)
    a.set_xlabel("frequência (MHz)")
    a.set_ylabel("dBc")
    a.set_title(f"(a) amostras do DDS: $f_{{out}}$ = {f_out / 1e6:.3f} MHz, $N = 32$, $P = 10$, $D = 8$".replace(".", ","),
                fontsize=8.5, loc="left")
    a.grid(color=GRID, lw=0.4)
    virgula(a)

    # (b) DAC com retenção de ordem zero: imagens em k f_clk ± f_out com envoltória sinc
    fo = 1e6
    ff = np.linspace(1, 3.2 * f_clk, 4000)
    env = 20 * np.log10(np.abs(np.sinc(ff / f_clk)) + 1e-9)
    f0, q = 1 / (2 * math.pi * 48 * 3.3e-9), 0.5
    hfil = 20 * np.log10(np.abs(1 / ((1j * ff / f0) ** 2 + 1j * ff / (f0 * q) + 1)))
    b.plot(ff / 1e6, env, color=GRAY, ls="--", lw=0.8, label=r"envoltória $|\mathrm{sinc}(f/f_{clk})|$")
    b.plot(ff / 1e6, hfil, color=TEAL, lw=0.9, label="filtro de reconstrução")
    linhas = [fo] + [kk * f_clk + s * fo for kk in (1, 2, 3) for s in (-1, 1) if kk * f_clk + s * fo < 3.2 * f_clk]
    for fl in linhas:
        g = 20 * np.log10(abs(np.sinc(fl / f_clk)))
        gf = g + 20 * np.log10(abs(1 / ((1j * fl / f0) ** 2 + 1j * fl / (f0 * q) + 1)))
        b.vlines(fl / 1e6, -100, g, color=INK, lw=1.1)
        b.plot(fl / 1e6, g, "o", color=INK, ms=2.5)
        b.plot(fl / 1e6, gf, "v", color=ACCENT, ms=3.5)
    b.plot([], [], "o", color=INK, ms=2.5, label="saída do DAC")
    b.plot([], [], "v", color=ACCENT, ms=3.5, label="após o filtro")
    b.set_xlim(0, 32)
    b.set_ylim(-100, 5)
    b.set_xlabel("frequência (MHz)")
    b.set_ylabel("dB")
    b.set_title("(b) saída do DAC para $f_{out}$ = 1 MHz e $f_{clk}$ = 10 MHz: imagens e filtro", fontsize=8.5,
                loc="left")
    b.grid(color=GRID, lw=0.4)
    b.legend(loc="lower left", frameon=False, ncol=2, fontsize=7)
    virgula(b)
    salvar(fig, "espectros")
    return sfdr


def sallen_key_db(f: np.ndarray | float, r: float, c: float) -> np.ndarray | float:
    """Ganho (dB) do Sallen-Key passa-baixas de ganho 1 com R e C iguais: Q = 0,5, (1 + s/w0)^-2."""
    f0 = 1 / (2 * math.pi * r * c)
    return -20 * np.log10(1 + (np.asarray(f) / f0) ** 2)


def fig_zoh_filtro():
    """Retenção de ordem zero e filtro de reconstrução, em um só painel (Cap. 2).

    Envoltória |sin(pi f/f_clk)/(pi f/f_clk)| para f_clk = 10 MHz, as raias de um seno em
    f_out = 262 143 Hz (a maior frequência do gerador) e as primeiras imagens em f_clk -/+ f_out,
    e a resposta dos dois filtros de reconstrução: o da simulação no LTspice e o da placa montada.
    Em escala logarítmica as duas imagens quase se sobrepõem, por isso um detalhe linear em torno
    de f_clk as mostra separadas."""
    f_clk, f_out = 10e6, 262_143
    filtros = [("filtro da primeira simulação (48 Ω, 3,3 nF)", 48.0, 3.3e-9, TEAL),
               ("filtro da placa montada (390 Ω, 2,2 nF)", 390.0, 2.2e-9, ACCENT)]
    raias = [f_out, f_clk - f_out, f_clk + f_out]
    piso = -112

    def zoh_db(f):
        return 20 * np.log10(np.abs(np.sinc(np.asarray(f) / f_clk)) + 1e-12)

    def desenhar(ax, ff, esc):
        """Envoltória, filtros e raias; esc converte Hz para a unidade do eixo x."""
        ax.plot(ff * esc, zoh_db(ff), color=GRAY, ls="--", lw=0.9)
        for _, r, c, cor in filtros:
            ax.plot(ff * esc, sallen_key_db(ff, r, c), color=cor, lw=1.2)
        for fl in raias:
            if not ff[0] <= fl <= ff[-1]:
                continue
            g = float(zoh_db(fl))
            ax.vlines(fl * esc, piso, g, color=INK, lw=0.8)
            ax.plot(fl * esc, g, "o", color=INK, ms=3, zorder=4)
            for _, r, c, cor in filtros:  # a mesma raia depois de cada filtro
                ax.plot(fl * esc, g + sallen_key_db(fl, r, c), "v", color=cor, ms=4.5, zorder=4)
        ax.axvline(f_clk * esc, color=INK, ls=":", lw=0.8)

    fig, ax = plt.subplots(figsize=(LARGURA, 3.6))
    ax.set_xscale("log")
    # os zeros da envoltória em k f_clk entram na grade para que os vales desçam até o fundo
    ff = np.union1d(np.logspace(4, math.log10(3e7), 6000), [f_clk, 2 * f_clk, 3 * f_clk])
    desenhar(ax, ff, 1)
    legenda = [(Line2D([], [], color=GRAY, ls="--", lw=0.9), r"retenção de ordem zero, $|H_{\mathrm{ZOH}}(f)|$"),
               (Line2D([], [], color=INK, lw=0.8, marker="o", ms=3),
                "raias na saída do DAC (▼: depois de cada filtro)")]
    for nome, r, c, cor in filtros:
        f0 = 1 / (2 * math.pi * r * c)
        f0_txt = f"{num(round(f0 / 1e6, 3))} MHz" if f0 >= 1e6 else f"{num(round(f0 / 1e3, 1))} kHz"
        legenda.append((Line2D([], [], color=cor, lw=1.2, marker="v", ms=4.5), f"{nome}, $f_0$ = {f0_txt}"))
    ax.text(f_clk * 1.04, 1.5, "$f_{clk}$", fontsize=8, va="bottom", ha="left")
    ax.text(f_out / 1.08, -22, "$f_{out}$ = 262 143 Hz", fontsize=7.5, ha="right", va="center")
    ax.set_xlim(1e4, 3e7)
    ax.set_ylim(piso, 8)
    ax.set_yticks(np.arange(-100, 1, 20))
    ax.set_xlabel("frequência (Hz)")
    ax.set_ylabel("magnitude (dB)")
    ax.grid(color=GRID, lw=0.4, which="major")
    ax.grid(color=GRID, lw=0.25, which="minor", alpha=0.6)

    # detalhe linear em torno de f_clk: as imagens em f_clk - f_out e f_clk + f_out
    z0, z1 = 9.55e6, 10.45e6
    det = ax.inset_axes([0.1, 0.08, 0.29, 0.5])
    desenhar(det, np.union1d(np.linspace(z0, z1, 1801), [f_clk]), 1e-6)
    det.set_xlim(z0 * 1e-6, z1 * 1e-6)
    det.set_ylim(piso, -6)
    det.set_xticks([(f_clk - f_out) * 1e-6, f_clk * 1e-6, (f_clk + f_out) * 1e-6])
    det.set_yticks([-100, -60, -20])
    det.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _p: num(round(v, 3))))
    det.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _p: db_txt(v, 0)))
    det.tick_params(labelsize=6.5, length=2, pad=1.5)
    det.grid(color=GRID, lw=0.3)
    det.set_title("detalhe em torno de $f_{clk}$, em MHz", fontsize=7, pad=3)
    for fl, txt in [(f_clk - f_out, "$f_{clk} - f_{out}$"), (f_clk + f_out, "$f_{clk} + f_{out}$")]:
        det.text(fl * 1e-6, -17, txt, fontsize=6.5, ha="center", va="center",
                 bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})

    fig.subplots_adjust(bottom=0.28)
    fig.legend(*zip(*legenda), loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False,
               fontsize=7.5)
    salvar(fig, "zoh_filtro")


# ---------------------------------------------------------------------------
# sistema
# ---------------------------------------------------------------------------

def fig_sistema():
    fig, ax = eixo_vazio(LARGURA, 3.3, (0, 16), (0, 8.4))
    grupos = [(0.1, 4.2, 3.3, 4.0, "PC"), (4.1, 0.4, 5.6, 7.8, "FPGA (DE2-115)"),
              (10.4, 0.4, 5.5, 7.8, "Placa analógica")]
    for x, y, w, h, t in grupos:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                            facecolor=LIGHT, edgecolor=GRID, lw=0.8))
        ax.text(x + 0.15, y + h - 0.12, t, ha="left", va="top", fontsize=8.5, fontweight="bold")
    caixa(ax, 0.4, 6.0, 2.9, 1.0, "interface gráfica\n(Python)", fs=8)
    caixa(ax, 0.4, 4.85, 2.9, 0.8, "quartus_stp", fs=8)
    seta(ax, 1.85, 6.0, 1.85, 5.65)
    ax.text(1.85, 4.75, "USB-Blaster", ha="center", va="top", fontsize=7, color=GRAY)
    caixa(ax, 4.4, 5.9, 2.75, 1.2, "Virtual JTAG\n(jtag_interface)", fs=7.5)
    caixa(ax, 4.4, 4.2, 2.75, 1.1, "PLL\n50 → 10 MHz", fs=7.5)
    caixa(ax, 4.4, 2.5, 2.75, 1.1, "reset_sync", fs=7.5)
    caixa(ax, 7.6, 2.5, 2.1, 4.6, "dds_core\n\nacumulador\nde fase\n\nLUT\n\nregistrador\nde saída", fs=7.5)
    seta(ax, 3.3, 5.25, 4.4, 6.5)
    seta(ax, 7.15, 6.5, 7.6, 6.5)
    seta(ax, 7.15, 4.75, 7.6, 4.75)
    seta(ax, 7.15, 3.05, 7.6, 3.05)
    ax.text(5.78, 1.35, "CLOCK_50, KEY[0]", fontsize=7, ha="center", color=GRAY)
    seta(ax, 5.78, 1.65, 5.78, 2.5)
    caixa(ax, 10.8, 5.6, 2.2, 1.5, "DAC0800", fs=7.5)
    caixa(ax, 13.45, 5.6, 2.2, 1.5, "conversor\ncorrente-\ntensão", fs=7.5)
    caixa(ax, 13.45, 3.2, 2.2, 1.5, "filtro de\nreconstrução", fs=7.5)
    caixa(ax, 10.8, 3.2, 2.2, 1.5, "ganho\najustável", fs=7.5)
    caixa(ax, 10.8, 0.9, 2.2, 1.5, "buffer\n(seguidor)", fs=7.5)
    seta(ax, 9.7, 6.35, 10.8, 6.35, "8 bits", dy=0.1, fs=7)
    seta(ax, 13.0, 6.35, 13.45, 6.35)
    seta(ax, 14.55, 5.6, 14.55, 4.7)
    seta(ax, 13.45, 3.95, 13.0, 3.95)
    seta(ax, 11.9, 3.2, 11.9, 2.4)
    seta(ax, 13.0, 1.65, 15.85, 1.65, "saída", dy=0.1, fs=7.5)
    salvar(fig, "sistema")


def fig_hierarquia():
    nos = [
        (0, "DDS", "top-level: pinos da DE2-115"),
        (1, "PLL", "50 MHz → 10 MHz (IP)"),
        (1, "reset_sync", "reset liberado em sincronia"),
        (1, "jtag_interface", "controle pelo PC"),
        (2, "jtag", "Virtual JTAG (IP)"),
        (2, "jtag_control", "lógica do controle"),
        (3, "vjtag_dr", "registrador DR (domínio do tck)"),
        (3, "cmd_sync", "travessia tck → 10 MHz"),
        (3, "control_registers", "frequência, forma, escrita na LUT"),
        (1, "dds_core", "núcleo do DDS (10 MHz)"),
        (2, "phase_accumulator", "acumulador de fase"),
        (3, "frequency_translator", "Hz → FTW"),
        (3, "word_adder", "FTW + fase"),
        (3, "phase_register", "registrador de 32 bits"),
        (3, "truncator", "fase(31..22)"),
        (2, "LUT", "fase → amplitude"),
        (3, "sine_LUT", "ROM do seno, 1024 × 8 (IP)"),
        (3, "saw_LUT", "ROM da onda triangular, 1024 × 8 (IP)"),
        (3, "sinc_LUT", "ROM do sinc, 1024 × 8 (IP)"),
        (3, "arbitrary_LUT", "RAM de duas portas (IP)"),
        (3, "out_mux", "seleção da forma"),
        (2, "output_register", "amostra para o DAC"),
        (1, "dac_clock", "clock do DAC no GPIO[1]"),
    ]
    dy, dx, h = 0.5, 1.25, 0.36
    n = len(nos)
    fig, ax = plt.subplots(figsize=(LARGURA, n * dy * 0.4 + 0.2))
    ax.set_xlim(0, 15)
    ax.set_ylim(-n * dy, 0.4)
    ax.axis("off")
    ultimo = {}
    for i, (d, nome, desc) in enumerate(nos):
        y = -i * dy
        x = d * dx
        w = 0.21 * len(nome) + 0.4
        ip = "(IP)" in desc
        ax.add_patch(patches.FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.06",
                                            facecolor=LIGHT if ip else "white", edgecolor=INK, lw=0.8))
        ax.text(x + w / 2, y, nome, ha="center", va="center", fontsize=7, family="DejaVu Sans Mono")
        ax.text(x + w + 0.2, y, desc, ha="left", va="center", fontsize=7.5, color=GRAY)
        if d > 0:
            px, py = ultimo[d - 1]
            ax.plot([px + 0.25, px + 0.25, x], [py - h / 2, y, y], color=GRAY, lw=0.7)
        ultimo[d] = (x, y)
    salvar(fig, "hierarquia")


def fig_out_mux_diagrama():
    """Estrutura do out_mux como o Quartus a infere (RTL Viewer), redesenhada: oito multiplexadores
    4:1, um por bit, com o mesmo sel[1..0]; o multiplexador i recebe o bit i de cada entrada."""
    mono = "DejaVu Sans Mono"
    xlim, ylim = (0, 13.6), (-12.85, 0.35)
    larg = 5.2
    fig = plt.figure(figsize=(larg, larg * (ylim[1] - ylim[0]) / (xlim[1] - xlim[0])))
    ax = fig.add_axes([0, 0, 1, 1])  # 1 unidade = 5,2 in / 13,6, com o eixo ocupando a figura
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    entradas = [("q_sine[7..0]", "(seno)", 6.3), ("q_saw[7..0]", "(triangular)", 5.9),
                ("q_sinc[7..0]", "(sinc)", 5.5), ("q_arb[7..0]", "(arbitrária)", 5.1)]
    x_sel, x_mux, w_mux, h_esq, h_dir, x_out = 7.1, 8.4, 1.2, 0.55, 0.28, 11.0
    pinos = [0.375, 0.125, -0.125, -0.375]       # sel = 00, 01, 10, 11, de cima para baixo
    ys = [-2.7 - 1.35 * i for i in range(8)]
    barra = {"color": INK, "lw": 1.8, "solid_capstyle": "butt"}
    fio = {"color": INK, "lw": 0.6}
    # portas de entrada e barramentos verticais
    ax.text(0.1, 0.0, "sel[1..0]", fontsize=7, family=mono, va="center")
    ax.plot([2.2, x_sel, x_sel], [0.0, 0.0, ys[-1] - 0.68], **barra)
    for j, (nome, desc, x) in enumerate(entradas):
        y = -0.45 * (j + 1)
        ax.text(0.1, y, nome, fontsize=7, family=mono, va="center")
        ax.text(2.25, y, desc, fontsize=7, color=GRAY, va="center")
        ax.plot([4.2, x, x], [y, y, ys[-1] + pinos[j]], **barra)
    for i, y in enumerate(ys):
        ultimo = i == len(ys) - 1
        # multiplexador
        xr = x_mux + w_mux
        ax.add_patch(plt.Polygon([(x_mux, y + h_esq), (xr, y + h_dir), (xr, y - h_dir), (x_mux, y - h_esq)],
                                 closed=True, facecolor=LIGHT, edgecolor=INK, lw=0.8, zorder=3))
        ax.text(x_mux + 0.78, y, f"Mux{i}", fontsize=6, ha="center", va="center", zorder=4)
        for k, dy in enumerate(pinos):
            ax.text(x_mux + 0.1, y + dy, f"{k:02b}", fontsize=5.5, ha="left", va="center", zorder=4)
        # bit i de cada entrada
        for (_, _, x), dy in zip(entradas, pinos):
            ax.plot([x, x_mux], [y + dy, y + dy], **fio)
            if not ultimo:
                ax.plot(x, y + dy, "o", color=INK, ms=2.2)
        ax.text(6.7, y + pinos[0] + 0.04, f"[{i}]", fontsize=5.5, family=mono, ha="center", va="bottom")
        # seleção, comum aos oito
        xs = x_mux + 0.6
        ax.plot([x_sel, xs, xs], [y - 0.68, y - 0.68, y - (h_esq + h_dir) / 2], **fio)
        if not ultimo:
            ax.plot(x_sel, y - 0.68, "o", color=INK, ms=2.2)
        # saída: bit i de qout
        ax.plot([xr, x_out], [y, y], **fio)
        ax.plot(x_out, y, "o", color=INK, ms=2.2)
        ax.text(x_out - 0.35, y + 0.06, f"[{i}]", fontsize=5.5, family=mono, ha="center", va="bottom")
    ax.plot([x_out, x_out, 11.9], [ys[-1], ys[0] + 1.1, ys[0] + 1.1], **barra)
    ax.text(12.0, ys[0] + 1.1, "qout[7..0]", fontsize=7, family=mono, va="center")
    salvar(fig, "out_mux_diagrama")


# ---------------------------------------------------------------------------
# tabelas e filtro
# ---------------------------------------------------------------------------

def read_mif(name: str) -> np.ndarray:
    text = (ROOT / "fpga" / "lut" / name).read_text(encoding="utf-8")
    return np.array([int(v) for v in re.findall(r"^\s*\d+\s*:\s*(\d+)\s*;", text, re.M)])


def fig_luts():
    tabs = [("(a) seno", "sine_1024x8.mif"), ("(b) triangular", "triangle_1024x8.mif"),
            ("(c) sinc", "sinc_1024x8.mif"), ("(d) ECG sintético", "ecg_1024x8.mif")]
    fig, axs = plt.subplots(2, 2, figsize=(LARGURA, 4.4), sharex=True, sharey=True,
                            gridspec_kw={"hspace": 0.62, "wspace": 0.08})
    for ax, (t, n) in zip(axs.flat, tabs):
        ax.plot(read_mif(n), color=ACCENT, lw=1.1)
        ax.set_title(t, fontsize=8.5, loc="left")
        ax.set_xlim(0, 1023)
        ax.set_ylim(-8, 263)
        ax.set_xticks([0, 256, 512, 768, 1023])
        ax.set_yticks([0, 64, 128, 192, 255])
        ax.grid(color=GRID, lw=0.4)
    for ax in axs.flat:  # eixo x numerado nos quatro painéis
        ax.tick_params(labelbottom=True)
        ax.set_xlabel("endereço")
    for ax in axs[:, 0]:
        ax.set_ylabel("código")
    salvar(fig, "luts")


def fig_filtro():
    r, c = 48.0, 3.3e-9
    f0 = 1 / (2 * math.pi * r * c)
    f = np.logspace(3, 8, 600)
    s = 1j * f / f0
    db = 20 * np.log10(np.abs(1 / (s ** 2 + 2 * s + 1)))
    f3 = f0 * math.sqrt(math.sqrt(2) - 1)
    fig, ax = plt.subplots(figsize=(LARGURA, 2.6))
    ax.semilogx(f, db, color=ACCENT, lw=1.4)
    for x, txt, cor in [(f3, f"$-3$ dB: {num(round(f3 / 1e3))} kHz", GRAY), (262143, "262 kHz", INK),
                        (10e6, "$f_{clk}$ = 10 MHz", TEAL)]:
        ax.axvline(x, color=cor, ls="--", lw=0.8)
        ax.text(x * 1.07, -66, txt, color=cor, fontsize=7.5, rotation=90, va="bottom")
    ax.set_xlim(1e3, 1e8)
    ax.set_ylim(-70, 5)
    ax.set_xlabel("frequência (Hz)")
    ax.set_ylabel("ganho (dB)")
    ax.grid(color=GRID, lw=0.4, which="both")
    salvar(fig, "filtro")


# ---------------------------------------------------------------------------
# simulação da placa analógica (LTspice)
# ---------------------------------------------------------------------------
# A Seção 4.5 usa a simulação TCC_correto.txt, a mais fiel à placa montada (499 Ω no subtrator,
# 390 Ω e 2,2 nF no filtro), exportada do LTspice com os nós V(differential), saída do conversor
# corrente-tensão, e V(filtered), saída filtrada (e invertida). A primeira simulação, de outubro
# (WAVEFORMS*.txt.gz, com 1 kΩ, 48 Ω e 3,3 nF, valores que não são os da placa), não é mais usada.

SPICE_FS = 100e6        # taxa da reamostragem uniforme (o LTspice grava com passo variável)
SPICE_T = 5e-3          # duração simulada: cinco períodos do seno de 1 kHz
SPICE_NH = 15           # harmônicas do ajuste, as mesmas da bancada (medir_seno)


def ler_spice() -> dict:
    """Lê TCC_correto.txt (tabulado, CRLF: tempo, V(differential), V(filtered)), reamostra os dois
    nós a 100 MS/s por interpolação linear e ajusta a cada um, por mínimos quadrados, um nível DC,
    a fundamental na frequência que o FPGA gera para 1 kHz e as harmônicas até a 15.ª."""
    dados = np.loadtxt(SPICE / "TCC_correto.txt", skiprows=1)
    t, dif, fil = dados[:, 0], dados[:, 1], dados[:, 2]
    tu = np.arange(int(round(SPICE_T * SPICE_FS))) / SPICE_FS
    sim = {"t": tu, "f": f_dds(1000), "dif": np.interp(tu, t, dif), "fil": np.interp(tu, t, fil)}
    for no in ("dif", "fil"):
        v = sim[no]
        p, m = ajuste_harmonico(tu, v, sim["f"], SPICE_NH)
        a = np.hypot(p[1::2], p[2::2])
        ideal = m[:, :3] @ p[:3]
        sim[no + "_aj"] = {
            "dc": p[0], "a": a[0], "fase": np.arctan2(-p[2], p[1]), "min": v.min(), "max": v.max(),
            "hd": 20 * np.log10(a[1:] / a[0]),  # 2.ª a 15.ª, em dBc
            "thd": 20 * np.log10(np.sqrt(np.sum(a[1:] ** 2)) / a[0]),
            "thd10": 20 * np.log10(np.sqrt(np.sum(a[1:10] ** 2)) / a[0]),
            "sinad": 20 * np.log10(a[0] / np.sqrt(2) / np.sqrt(np.mean((v - ideal) ** 2))),
        }
    return sim


def espectro_spice(v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """FFT dos 5 ms reamostrados, com janela de Hann (resolução de 200 Hz), em dBc: normalizada
    pela raia da fundamental de 1 kHz."""
    x = (v - v.mean()) * np.hanning(len(v))
    esp = np.abs(np.fft.rfft(x))
    f = np.fft.rfftfreq(len(v), 1 / SPICE_FS)
    k1 = int(np.argmin(np.abs(f - 1e3)))
    return f, 20 * np.log10(esp / esp[k1] + 1e-30)


def pico(f: np.ndarray, db: np.ndarray, f_alvo: float, raias: int = 3) -> int:
    """Índice da maior raia a até +-raias de f_alvo."""
    i = int(np.argmin(np.abs(f - f_alvo)))
    j = np.arange(max(i - raias, 0), i + raias + 1)
    return int(j[np.argmax(db[j])])


def fig_spice_tempo(sim: dict) -> None:
    """(a) os dois nós nos 5 ms; (b) uma subida do conversor e a saída filtrada, com o sinal trocado."""
    t, dif, fil = sim["t"], sim["dif"], sim["fil"]
    fig, (a, b) = plt.subplots(2, 1, figsize=(LARGURA, 4.6), gridspec_kw={"hspace": 0.55})
    a.plot(t * 1e3, dif, color=GRAY, lw=1.0, label="saída do conversor corrente-tensão")
    a.plot(t * 1e3, fil, color=ACCENT, lw=1.2, label="saída filtrada (invertida)")
    a.set_xlim(0, 5)
    a.set_ylim(-1.75, 1.25)
    a.set_yticks([-1, -0.5, 0, 0.5, 1])
    a.set_xlabel("tempo (ms)")
    a.set_ylabel("tensão (V)")
    a.set_title("(a) seno de 1 kHz: cinco períodos", fontsize=8.5, loc="left")
    a.legend(loc="lower center", frameon=False, ncol=2)
    a.grid(color=GRID, lw=0.4)
    virgula(a)
    # detalhe em torno da subida do conversor que passa pelo meio da escala perto de 2 ms
    sobe = np.flatnonzero((dif[:-1] < sim["dif_aj"]["dc"]) & (dif[1:] >= sim["dif_aj"]["dc"]))
    t0 = t[sobe[np.argmin(np.abs(t[sobe] - 2e-3))]] - 6e-6
    m = (t >= t0) & (t <= t0 + 12e-6)
    b.plot((t[m] - t0) * 1e6, dif[m] * 1e3, color=INK, lw=1.0, label="antes do filtro (conversor)")
    b.plot((t[m] - t0) * 1e6, -fil[m] * 1e3, color=ACCENT, lw=1.3, label="depois do filtro, com o sinal trocado")
    b.set_xlim(0, 12)
    b.set_xlabel("tempo (µs)")
    b.set_ylabel("tensão (mV)")
    b.set_title("(b) detalhe de uma subida: degraus de um código e o sinal filtrado", fontsize=8.5, loc="left")
    b.legend(loc="upper left", frameon=False)
    b.grid(color=GRID, lw=0.4)
    virgula(b)
    salvar(fig, "spice_tempo")


def fig_spice_fft(sim: dict) -> dict:
    """(a) espectro dos dois nós até 50 MHz; (b) detalhe linear das harmônicas da saída filtrada.
    Devolve os níveis das imagens da tabela e do clock, citados no texto."""
    f, db_dif = espectro_spice(sim["dif"])
    _, db_fil = espectro_spice(sim["fil"])
    f1 = sim["f"]
    niveis = {}
    for nome, fa in [("tabela", 1023 * f1), ("tabela+", 1025 * f1), ("clock", F_CLK - f1),
                     ("clock+", F_CLK + f1)]:
        niveis[nome] = (db_dif[pico(f, db_dif, fa)], db_fil[pico(f, db_fil, fa)])

    fig, (a, b) = plt.subplots(2, 1, figsize=(LARGURA, 5.4), gridspec_kw={"hspace": 0.5})
    a.semilogx(f[1:], db_dif[1:], color=GRAY, lw=0.5, label="saída do conversor corrente-tensão", rasterized=True)
    a.semilogx(f[1:], db_fil[1:], color=ACCENT, lw=0.5, label="saída filtrada", rasterized=True)
    a.annotate("harmônicas: ver (b)", xy=(6e3, -55), ha="center", fontsize=7.5, color=INK)
    seta_ = {"arrowstyle": "-|>", "color": INK, "lw": 0.7, "mutation_scale": 7, "shrinkB": 1}
    i_t = pico(f, db_dif, 1023 * f1)
    a.annotate(f"1024$f$ ± $f$: {db_txt(niveis['tabela'][0])} dBc no conversor\n"
               f"e {db_txt(niveis['tabela'][1])} dBc na saída filtrada",
               xy=(f[i_t], db_dif[i_t]), xytext=(1.6e3, -22), fontsize=7.5, ha="left", va="center",
               arrowprops={**seta_, "relpos": (1, 0.5)}, linespacing=1.1)
    i_c = pico(f, db_dif, F_CLK - f1)
    a.annotate(f"$f_{{clk}}$ ± $f$: {db_txt(niveis['clock'][0])} dBc no conversor\n"
               f"e {db_txt(niveis['clock'][1], 0)} dBc na saída filtrada",
               xy=(f[i_c], db_dif[i_c]), xytext=(4.5e7, -22), fontsize=7.5, ha="right", va="center",
               arrowprops={**seta_, "relpos": (0.75, 0)}, linespacing=1.1)
    a.set_xlim(200, SPICE_FS / 2)
    a.set_ylim(-180, 10)
    a.set_yticks(np.arange(-180, 1, 20))
    a.set_xlabel("frequência (Hz)")
    a.set_ylabel("dBc")
    a.set_title("(a) espectro completo", fontsize=8.5, loc="left")
    a.grid(color=GRID, lw=0.4, which="major")
    leg = a.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False, fontsize=7.5,
                   borderaxespad=0.2)
    for linha in leg.get_lines():
        linha.set_linewidth(1.5)

    # (b) detalhe linear até 20 kHz: cada harmônica da saída filtrada, com ordem e nível
    n_h = 20
    m = (f > 0) & (f <= (n_h + 0.5) * f1)
    b.plot(f[m] / 1e3, db_fil[m], color=ACCENT, lw=0.8)
    marcadas, outras = [], []
    for h in range(2, n_h + 1):
        i = int(np.argmin(np.abs(f - h * f1)))
        viz = np.r_[db_fil[i - 4:i - 1], db_fil[i + 2:i + 5]]  # raias vizinhas, fora do próprio pico
        (marcadas if db_fil[i] > viz.max() + 6 else outras).append((h, i))
    for h, i in marcadas:
        b.plot(f[i] / 1e3, db_fil[i] + 2.5, "v", color=INK, ms=3.5)
        b.text(f[i] / 1e3, db_fil[i] + 6, f"{h}.ª\n{db_txt(db_fil[i])}", fontsize=6.5, ha="center",
               va="bottom", linespacing=1.1)
    b.annotate(f"fundamental, {num(round(f1 / 1e3, 3))} kHz", xy=(f1 / 1e3, 0), xytext=(f1 / 1e3 + 0.5, -6),
               fontsize=7, ha="left", va="center")
    if outras:
        resto = max(db_fil[i] for _, i in outras)
        b.text(n_h + 0.3, -6, f"não marcadas: abaixo de {db_txt(math.ceil(resto), 0)} dBc", fontsize=7,
               ha="right", va="top", color=GRAY)
    b.set_xlim(0, n_h + 0.5)
    b.set_xticks(range(0, n_h + 1, 2))
    b.set_ylim(-150, 8)
    b.set_xlabel("frequência (kHz)")
    b.set_ylabel("dBc")
    b.set_title("(b) detalhe até 20 kHz: harmônicas na saída filtrada (ordem e nível em dBc)", fontsize=8.5,
                loc="left")
    b.grid(color=GRID, lw=0.4)
    virgula(b, "x")
    salvar(fig, "spice_fft")
    return niveis


def spice() -> None:
    """Figuras da Seção 4.5 e os números da Tabela tab:spice, impressos para conferência."""
    sim = ler_spice()
    fig_spice_tempo(sim)
    niveis = fig_spice_fft(sim)
    d, fl = sim["dif_aj"], sim["fil_aj"]
    # atraso da fundamental entre os dois nós, descontada a inversão (meia volta)
    dfase = (fl["fase"] - d["fase"] - np.pi + np.pi) % (2 * np.pi) - np.pi
    print("  simulação TCC_correto (reamostrada a 100 MS/s; ajuste até a 15.ª harmônica):")
    for nome, aj in [("conversor", d), ("saída filtrada", fl)]:
        ordem = int(np.argmax(aj["hd"])) + 2
        print(f"    {nome:15s} {aj['min']:+.4f} a {aj['max']:+.4f} V  DC {aj['dc'] * 1e3:+.2f} mV  "
              f"fundamental {2 * aj['a']:.4f} Vpp  THD 2.ª-15.ª {aj['thd']:.1f} dBc (2.ª-10.ª {aj['thd10']:.1f})  "
              f"maior: {ordem}.ª {aj['hd'][ordem - 2]:.1f} dBc  SINAD {aj['sinad']:.1f} dB")
    print(f"    ganho {fl['a'] / d['a']:.4f} (invertido)  atraso em 1 kHz {-dfase / (2 * np.pi * sim['f']) * 1e6:.3f} µs")
    for nome, (vd, vf) in niveis.items():
        print(f"    imagem {nome:8s}: {vd:6.1f} dBc no conversor, {vf:6.1f} dBc na saída filtrada")


# ---------------------------------------------------------------------------
# bancada: capturas do osciloscópio (analog/resultados)
# ---------------------------------------------------------------------------

FTW_K, FTW_SHIFT, F_CLK = 7205759404, 24, 10e6  # os mesmos do dds_pkg
# capturas, na ordem do apêndice: saída da placa (AB) e saída do subtrator
TELAS = [("AB", n) for n in ["seno_10Hz", "seno_100Hz", "seno_1kHz", "seno_10kHz", "rampa_100Hz", "sinc_100Hz",
                             "ecg_100Hz", "fft_pico_harmonico", "fft_aliasing", "fft_10kHz_subamostrado"]]
TELAS += [("subtrator", n) for n in ["seno_10kHz", "seno_20kHz", "seno_30kHz"]]


def f_dds(f_hz: int) -> float:
    """Frequência que o FPGA gera de fato para f_hz pedidos (palavra de sintonia truncada)."""
    return ((f_hz * FTW_K) >> FTW_SHIFT) * F_CLK / 2**32


def ler_captura(ponto: str, nome: str) -> tuple[np.ndarray, np.ndarray]:
    """CSV do TBS1102B: metadados nas colunas 1 e 2; tempo (ou frequência) e valor nas 4 e 5."""
    x, y = [], []
    with open(BANCADA / ponto / nome / f"{nome}.csv") as fh:
        for linha in fh:
            c = linha.split(",")
            x.append(float(c[3]))
            y.append(float(c[4]))
    return np.array(x), np.array(y)


def ajuste_harmonico(t: np.ndarray, v: np.ndarray, f: float, nh: int = 1):
    """Mínimos quadrados de um nível DC, da componente em f e das harmônicas até nh."""
    cols = [np.ones_like(t)]
    for k in range(1, nh + 1):
        cols += [np.cos(2 * np.pi * k * f * t), np.sin(2 * np.pi * k * f * t)]
    m = np.column_stack(cols)
    p, *_ = np.linalg.lstsq(m, v, rcond=None)
    return p, m


def medir_seno(ponto: str, nome: str, f_pedida: int) -> dict:
    """Frequência, amplitude, SINAD e THD de uma captura de seno.

    A frequência é procurada a até 50 ppm da gerada pelo FPGA (a tolerância do cristal e da
    base de tempo do osciloscópio); o seno ideal é o da fundamental ajustada, e o SINAD compara
    a fundamental com todo o resto (harmônicas, ruído e a quantização dos dois conversores)."""
    t, v = ler_captura(ponto, nome)
    f0 = f_dds(f_pedida)
    fs = np.linspace(f0 * (1 - 5e-5), f0 * (1 + 5e-5), 201)
    erro = [np.sum((v - m @ p) ** 2) for p, m in (ajuste_harmonico(t, v, f) for f in fs)]
    f = fs[int(np.argmin(erro))]
    p, m = ajuste_harmonico(t, v, f, 15)
    a = np.hypot(p[1::2], p[2::2])
    ideal = m[:, :3] @ p[:3]
    sinad = 20 * np.log10(a[0] / np.sqrt(2) / np.sqrt(np.mean((v - ideal) ** 2)))
    return {"ponto": ponto, "nome": nome, "t": t, "v": v, "ideal": ideal, "dc": p[0], "a": a[0], "f": f,
            "f_dds": f0, "vpp": 2 * a[0], "sinad": sinad, "enob": (sinad - 1.76) / 6.02,
            "thd": 20 * np.log10(np.sqrt(np.sum(a[1:] ** 2)) / a[0])}


def eixo_tempo(ax, t, v, cor=ACCENT, lw=0.9, **kw):
    """Desenha v (V) em mV contra o tempo em ms ou µs, conforme a janela."""
    esc, un = (1e6, "µs") if t[-1] - t[0] < 2e-3 else (1e3, "ms")
    ax.plot((t - t[0]) * esc, v * 1e3, color=cor, lw=lw, **kw)
    ax.set_xlim(0, (t[-1] - t[0]) * esc)
    ax.set_xlabel(f"tempo ({un})")
    ax.grid(color=GRID, lw=0.4)
    virgula(ax)


def fig_bancada_senos(senos: list[dict]):
    fig, axs = plt.subplots(2, 2, figsize=(LARGURA, 4.6), gridspec_kw={"hspace": 0.62, "wspace": 0.28})
    fig.subplots_adjust(bottom=0.17)
    for ax, s, rot, f in zip(axs.flat, senos, "abcd", ["10 Hz", "100 Hz", "1 kHz", "10 kHz"]):
        eixo_tempo(ax, s["t"], s["v"], label="medido")
        eixo_tempo(ax, s["t"], s["ideal"], cor=INK, lw=0.7, ls=(0, (4, 2)), label="seno ajustado")
        ax.set_ylabel("tensão (mV)")
        ax.set_title(f"({rot}) {f}", fontsize=8.5, loc="left")
    fig.legend(*axs[0, 0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.0))
    salvar(fig, "bancada_senos")


def fig_bancada_formas():
    fig, axs = plt.subplots(1, 3, figsize=(LARGURA, 1.9), gridspec_kw={"wspace": 0.35})
    for ax, (nome, titulo), rot in zip(axs, [("rampa_100Hz", "triangular"), ("sinc_100Hz", "sinc"),
                                            ("ecg_100Hz", "arbitrária (ECG)")], "abc"):
        t, v = ler_captura("AB", nome)
        eixo_tempo(ax, t, v)
        ax.set_title(f"({rot}) {titulo}", fontsize=8.5, loc="left")
    axs[0].set_ylabel("tensão (mV)")
    salvar(fig, "bancada_formas")


def fig_bancada_cruzamento(senos: list[dict]):
    """Um período de cada captura, centrado numa subida, com a amplitude normalizada."""
    fig, axs = plt.subplots(1, 3, figsize=(LARGURA, 2.0), sharey=True, gridspec_kw={"wspace": 0.12})
    titulos = {("AB", "seno_10kHz"): "(a) saída, 10 kHz", ("subtrator", "seno_10kHz"): "(b) subtrator, 10 kHz",
               ("subtrator", "seno_30kHz"): "(c) subtrator, 30 kHz"}
    for ax, s in zip(axs, senos):
        ideal = s["ideal"] - s["dc"]
        sobe = np.where((ideal[:-1] < 0) & (ideal[1:] >= 0))[0]
        periodo = 1 / s["f"]
        t0 = s["t"][sobe[len(sobe) // 2]]
        m = np.abs(s["t"] - t0) <= periodo / 2
        x = (s["t"][m] - t0) * 1e6
        ax.plot(x, (s["v"][m] - s["dc"]) / s["a"], color=ACCENT, lw=0.9, label="medido")
        ax.plot(x, ideal[m] / s["a"], color=INK, lw=0.7, ls=(0, (4, 2)), label="seno ajustado")
        ax.set_xlim(x[0], x[-1])
        ax.set_ylim(-1.35, 1.35)
        ax.set_xlabel("tempo (µs)")
        ax.set_title(titulos[(s["ponto"], s["nome"])], fontsize=8.5, loc="left")
        ax.grid(color=GRID, lw=0.4)
        virgula(ax)
    axs[0].set_ylabel("tensão / amplitude")
    salvar(fig, "bancada_cruzamento")


def milhar(v: float, casas: int = 0) -> str:
    """Número com espaço como separador de milhar e vírgula decimal: 5050.5 -> '5 050,5'."""
    return f"{v:,.{casas}f}".replace(",", " ").replace(".", ",")


def fig_bancada_fft(s100: dict, s10k: dict):
    """FFT do TBS1102B (2048 amostras, janela retangular, 1024 raias exportadas em dBV eficaz).

    Cada painel é normalizado pela portadora medida no domínio do tempo (amplitude ajustada nas
    capturas seno_100Hz e seno_10kHz), e não pela maior raia: em (b), com janela de 20,48 µs, a
    raia de 0 Hz guarda o valor do seno durante a janela, e não a fundamental de 100 Hz. A taxa de
    amostragem de cada captura é o intervalo entre raias vezes 2048."""
    paineis = [  # captura, seno de referência, escala do eixo x, unidade, título
        ("fft_pico_harmonico", s100, 1, "Hz", "(a) seno de 100 Hz, amostrado a {fs} S/s", 1),
        ("fft_aliasing", s100, 1e-6, "MHz", "(b) seno de 100 Hz, amostrado a {fs} MS/s", 0),
        ("fft_10kHz_subamostrado", s10k, 1, "Hz",
         "(c) seno de 10 kHz, amostrado a {fs} S/s: $\\mathit{{aliasing}}$ do osciloscópio", 2),
    ]
    seta = {"arrowstyle": "-|>", "color": INK, "lw": 0.6, "mutation_scale": 7, "shrinkB": 1.5}
    fig, axs = plt.subplots(3, 1, figsize=(LARGURA, 6.3), gridspec_kw={"hspace": 0.72})
    dados = []
    for ax, (nome, sn, esc, un, tit, casas) in zip(axs, paineis):
        f, dbv = ler_captura("AB", nome)
        dbc = dbv - 20 * math.log10(sn["a"] / math.sqrt(2))  # portadora em dBV eficaz
        fs = (f[1] - f[0]) * 2048
        limite = dbc.min()  # o limite inferior da tela, e não um piso de ruído medido
        dados.append((f, dbc, fs))
        ax.plot(f * esc, dbc, color=ACCENT, lw=0.6)
        ax.axhline(limite, color=GRAY, ls="--", lw=0.7)
        ax.text(f[-1] * esc * 0.995, limite - 1.5, f"limite inferior da tela: {db_txt(limite)} dBc", fontsize=6.5,
                color=GRAY, ha="right", va="top")
        ax.set_xlim(0, f[-1] * esc)
        ax.set_ylim(-81, 24)
        ax.set_yticks(np.arange(-60, 1, 20))
        ax.set_ylabel("dBc")
        ax.set_xlabel(f"frequência ({un})")
        ax.set_title(tit.format(fs=milhar(fs * esc, casas)), fontsize=8.5, loc="left")
        ax.grid(color=GRID, lw=0.4)
        virgula(ax, "x")

    def marca(ax, f, dbc, f_alvo, texto, xy_txt, esc=1.0):
        """Seta no pico mais próximo de f_alvo, com frequência e nível (em dBc) no rótulo."""
        i = int(np.argmin(np.abs(f - f_alvo)))
        i = max(range(max(i - 2, 0), i + 3), key=lambda j: dbc[j])
        rot = texto.format(f=milhar(f[i]), f_mhz=f"{f[i] / 1e6:.2f}".replace(".", ","), db=db_txt(dbc[i]))
        ax.annotate(rot, xy=(f[i] * esc, dbc[i]), xytext=xy_txt, fontsize=7, ha="left", va="center",
                    arrowprops=seta, linespacing=1.1)
        return f[i]

    # (a) 100 Hz cai entre duas raias: a janela retangular tira cerca de 3 dB do pico
    f, dbc, fs = dados[0]
    marca(axs[0], f, dbc, 100, "raia de {f} Hz: {db} dBc\n(100 Hz cai entre duas raias)", (330, 10))
    axs[0].text(f[-1] * 0.99, -30, "harmônicas encobertas pelo espalhamento\nda janela retangular", fontsize=7,
                color=GRAY, ha="right", va="center")
    # (b) até 50 MHz: f_clk, raia de 0 Hz e as duas maiores componentes
    f, dbc, fs = dados[1]
    axs[1].set_xticks(np.arange(0, 51, 10))
    axs[1].axvline(F_CLK / 1e6, color=INK, ls="--", lw=0.8)
    axs[1].text(F_CLK / 1e6 + 0.4, 19, "$f_{clk}$", fontsize=8, ha="left", va="center")
    marca(axs[1], f, dbc, 1.46e6, "{f_mhz} MHz\n{db} dBc", (3.2, -22), esc=1e-6)
    marca(axs[1], f, dbc, 10.30e6, "{f_mhz} MHz\n{db} dBc", (14.5, -30), esc=1e-6)
    axs[1].annotate(f"raia de 0 Hz ({db_txt(dbc[0])} dBc): valor do seno durante a janela de "
                    f"{num(round(2048 / fs * 1e6, 2))} µs", xy=(0.15, dbc[0]), xytext=(13, 10), fontsize=7,
                    ha="left", va="center", arrowprops=seta)
    # (c) 10 kHz a 2 525 S/s: a fundamental aparece dobrada em f_a = |f - k fs|; enquanto h f_a < fs/2,
    # a harmônica h aparece em h f_a
    f, dbc, fs = dados[2]
    f_a = abs(s10k["f"] - round(s10k["f"] / fs) * fs)
    f_a = marca(axs[2], f, dbc, f_a, "fundamental (10 kHz)\nem {f} Hz: {db} dBc", (130, 12))
    for h, xy_txt in [(3, (380, 12)), (5, (565, 12)), (6, (750, 12))]:
        marca(axs[2], f, dbc, h * f_a, f"{h}.ª: {{f}} Hz\n{{db}} dBc", xy_txt)
    salvar(fig, "bancada_fft")


# Medidas complementares de 8 dez. 2026 (analog/resultados/correcoes). Na transferência estática, o
# multímetro (Minipa MDM-8145A) leu a saída do subtrator com a forma arbitrária carregada com uma
# tabela de código constante (fpga/lut/teste_dc_N.txt); as leituras estão nas fotos diff.jpeg de
# cada pasta 02_estatico/codigo_N.
CORRECOES = BANCADA / "correcoes"
ESTATICO = {0: 1.0059, 1: 0.9981, 64: 0.4994, 127: 0.0018, 128: -0.0062, 192: -0.5134, 254: -1.0034,
            255: -1.0118}
R_SUB, I_REF = 499.0, 2e-3  # resistores do subtrator montados (R3 a R6) e corrente de referência nominal


def ler_tek(caminho: Path) -> tuple[np.ndarray, np.ndarray]:
    """CSV de um canal do TBS1102B (Save All: F000nCHm.CSV), no mesmo formato de ler_captura."""
    x, y = [], []
    with open(caminho) as fh:
        for linha in fh:
            c = linha.split(",")
            x.append(float(c[3]))
            y.append(float(c[4]))
    return np.array(x), np.array(y)


def fig_bancada_estatico() -> None:
    """(a) tensão na saída do subtrator para os oito códigos, sobre a reta prevista com 499 Ω e
    I_REF = 2 mA: V = R I_REF (255 - 2n)/256; (b) desvio de cada ponto, em LSB medido, em relação
    à reta prevista e à reta que passa pelos extremos (não linearidade integral)."""
    n = np.array(sorted(ESTATICO), dtype=float)
    v = np.array([ESTATICO[k] for k in sorted(ESTATICO)])
    prev = lambda c: R_SUB * I_REF * (255 - 2 * c) / 256  # noqa: E731
    incl = (v[-1] - v[0]) / 255  # inclinação da reta pelos extremos (V por código)
    lsb = abs(incl)
    inl = (v - (v[0] + incl * n)) / lsb
    err = (v - prev(n)) / lsb
    fig, (a, b) = plt.subplots(1, 2, figsize=(LARGURA, 2.7), gridspec_kw={"wspace": 0.32})
    fig.subplots_adjust(bottom=0.33)
    cc = np.array([0, 255])
    a.plot(cc, prev(cc), color=GRAY, lw=0.9, ls=(0, (4, 2)), label="previsto (499 Ω e $I_{REF}$ = 2 mA)")
    a.plot(n, v, "o", color=ACCENT, ms=4, label="medido (multímetro)")
    a.set_xlim(-8, 263)
    a.set_xticks([0, 64, 128, 192, 255])
    a.set_ylim(-1.2, 1.2)
    a.set_xlabel("código")
    a.set_ylabel("tensão (V)")
    a.set_title("(a) saída do subtrator", fontsize=8.5, loc="left")
    a.grid(color=GRID, lw=0.4)
    virgula(a)
    b.axhline(0, color=INK, lw=0.6)
    b.plot(n, err, "s", color=GRAY, ms=3.5, label="em relação ao previsto")
    b.plot(n, inl, "D", color=TEAL, ms=3.5, label="em relação à reta pelos extremos")
    b.set_xlim(-8, 263)
    b.set_xticks([0, 64, 128, 192, 255])
    b.set_ylim(-2.75, 2.0)
    b.set_xlabel("código")
    b.set_ylabel(f"desvio (LSB = {num(round(lsb * 1e3, 2))} mV)")
    b.set_title("(b) desvio de cada ponto", fontsize=8.5, loc="left")
    b.grid(color=GRID, lw=0.4)
    virgula(b)
    h = a.get_legend_handles_labels()
    hb = b.get_legend_handles_labels()
    fig.legend(h[0] + hb[0], h[1] + hb[1], loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.0), fontsize=7.5)
    salvar(fig, "bancada_estatico")
    print("  transferência estática (subtrator):")
    print(f"    excursão {(v[0] - v[-1]):.4f} V; R I_REF = {(v[0] - v[-1]) * 256 / 510:.4f} V; "
          f"I_REF = {(v[0] - v[-1]) * 256 / 510 / R_SUB * 1e3:.3f} mA (com 499 Ω)")
    print(f"    reta pelos extremos {incl * 1e3:.3f} mV/código; offset {(v[0] + v[-1]) / 2 * 1e3:+.1f} mV; "
          f"INL máx {np.abs(inl).max():.2f} LSB; desvio do previsto de {err.min():+.2f} a {err.max():+.2f} LSB")
    print("    código, medido, previsto, INL: " + "; ".join(
        f"{int(c)}: {x:+.4f} {prev(c):+.4f} {i:+.2f}" for c, x, i in zip(n, v, inl)))


def fig_bancada_evento() -> None:
    """Evento perto do meio da escala (etapa 2.2): CH1 no pino 4 do DAC (I_OUT), acoplamento AC; CH2 na
    saída do subtrator, acoplamento DC; 500 ns/div, (a) Sample e (b) Average 128. O evento tem duas
    fases: o pino 4 desce ~0,99 V por ~1 µs com o subtrator quase parado; quando o pino 4 volta, o
    subtrator cai ~0,52 V e volta em rampa."""
    pastas = [("sample_zoom", "(a) aquisição simples"), ("average", "(b) média de 128 aquisições")]
    fig, axs = plt.subplots(1, 2, figsize=(LARGURA, 2.5), sharey=True, gridspec_kw={"wspace": 0.1})
    fig.subplots_adjust(bottom=0.3)
    print("  evento perto do meio da escala (pino 4 e subtrator):")
    for ax, (pasta, titulo) in zip(axs, pastas):
        t, p4 = ler_tek(next((CORRECOES / "02_evento_2.2" / pasta).glob("F*CH1.CSV")))
        _, sub = ler_tek(next((CORRECOES / "02_evento_2.2" / pasta).glob("F*CH2.CSV")))
        ax.plot(t * 1e6, p4, color=TEAL, lw=0.8, label="pino 4 do DAC ($I_{OUT}$), acoplamento AC")
        ax.plot(t * 1e6, sub, color=ACCENT, lw=0.8, label="saída do subtrator, acoplamento DC")
        ax.set_xlim(t[0] * 1e6, t[-1] * 1e6)
        ax.set_ylim(-1.15, 0.25)
        ax.set_xlabel("tempo (µs)")
        ax.set_title(titulo, fontsize=8.5, loc="left")
        ax.grid(color=GRID, lw=0.4)
        virgula(ax)
        # números do texto (tempo a partir do disparo): fase 1, pulso do pino 4 (largura à meia
        # altura); fase 2, queda do subtrator quando o pino 4 volta e inclinação da rampa de retorno
        k = np.ones(15) / 15  # média móvel de 15 pontos (30 ns), só para os números impressos
        p4s, subs = np.convolve(p4, k, "same"), np.convolve(sub, k, "same")
        b4, bs = np.mean(p4[t < -1.5e-6]), np.mean(sub[t < -1.5e-6])
        patamar = np.median(p4[(t > -0.6e-6) & (t < -0.36e-6)]) - b4
        abaixo = np.flatnonzero(p4s < b4 + patamar / 2)
        fase1 = (t > t[abaixo[0]]) & (t < t[abaixo[-1]] - 0.1e-6)  # até o pino 4 começar a voltar
        i2 = np.flatnonzero(t > t[abaixo[-1]] - 0.2e-6)[np.argmin(subs[t > t[abaixo[-1]] - 0.2e-6])]
        rampa = (t > t[i2] + 0.15e-6) & (t < t[i2] + 0.95e-6)
        # fim da rampa: a saída do subtrator volta a até 10 mV do nível anterior
        fim = np.flatnonzero((t > t[i2]) & (subs - bs > -0.01))[0]
        print(f"    {pasta:12s} fase 1: pino 4 {patamar:+.3f} V de {t[abaixo[0]] * 1e6:+.2f} a "
              f"{t[abaixo[-1]] * 1e6:+.2f} µs; subtrator de {(subs[fase1].min() - bs) * 1e3:+.0f} a "
              f"{(subs[fase1].max() - bs) * 1e3:+.0f} mV | fase 2: subtrator {subs[i2] - bs:+.3f} V em "
              f"{t[i2] * 1e6:+.2f} µs; volta em {(t[fim] - t[i2]) * 1e6:.2f} µs "
              f"({(bs - subs[i2]) / (t[fim] - t[i2]) * 1e-6:.2f} V/µs em média; "
              f"{np.polyfit(t[rampa], sub[rampa], 1)[0] * 1e-6:.2f} V/µs no trecho central)")
        fora = (t < -1.5e-6) | (t > 1.3e-6)
        print(f"    {'':12s} fora do evento: pino 4 {np.polyfit(t[fora], p4[fora], 1)[0] * 1e-3:+.2f} mV/µs, "
              f"subtrator {np.polyfit(t[fora], sub[fora], 1)[0] * 1e-3:+.2f} mV/µs, nível {bs * 1e3:+.1f} mV")
    axs[0].set_ylabel("tensão (V)")
    fig.legend(*axs[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.0), fontsize=7.5)
    salvar(fig, "bancada_evento")


# Resposta em frequência do filtro de reconstrução (9 dez. 2026): o filtro montado em separado
# (R7 = R9 = 390 Ω, C1 = C2 = 2,2 nF, com outro TL074), seno de ~10 Vpp do gerador POL-40MAX em
# 30 frequências de 1 a 300 kHz; CH1 na entrada e CH2 na saída, capturados pelo osklink e
# demodulados por lock-in (bode.py do osklink). O _bode.csv traz f, A1, A2, mag_db, phase_deg, ...
# A simulação .ac do mesmo filtro no LTspice está em filtro_ac.txt ("Freq.<TAB>V(n001)", depois
# linhas "f<TAB>(xdB,y°)", com o sinal de grau em latin-1: lido em bytes).
FILTRO_BODE = CORRECOES / "03_filtro" / "ensaio_2026-12-09_15-54-58_bode.csv"
FILTRO_AC = SPICE / "filtro_ac.txt"


def ler_filtro_ac() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Frequência (Hz), ganho (dB) e fase (graus, desenrolada) da exportação .ac do LTspice."""
    linha_ac = re.compile(rb"^([0-9.eE+-]+)\t\(([0-9.eE+-]+)dB,([0-9.eE+-]+)")
    f, db, fase = [], [], []
    with open(FILTRO_AC, "rb") as fh:
        for linha in fh:
            m = linha_ac.match(linha)
            if m:
                f.append(float(m[1]))
                db.append(float(m[2]))
                fase.append(float(m[3]))
    return np.array(f), np.array(db), np.degrees(np.unwrap(np.radians(fase)))


def cruzamento_log(f: np.ndarray, y: np.ndarray, nivel: float) -> float:
    """Frequência em que y (decrescente) cruza o nível, por interpolação em log f."""
    i = int(np.flatnonzero(y < nivel)[0])
    return float(10 ** np.interp(nivel, [y[i], y[i - 1]], np.log10([f[i], f[i - 1]])))


def fig_filtro_medido() -> None:
    """(a) ganho e (b) fase do filtro de reconstrução, medidos (lock-in) e simulados (LTspice .ac);
    (c) diferença medido - simulado, nas frequências medidas."""
    med = np.genfromtxt(FILTRO_BODE, delimiter=",", names=True)
    fm, dbm, fsm = med["f"], med["mag_db"], med["phase_deg"]
    fs, dbs, fss = ler_filtro_ac()
    dbi = np.interp(np.log10(fm), np.log10(fs), dbs)  # LTspice nas frequências medidas
    fsi = np.interp(np.log10(fm), np.log10(fs), fss)
    fsm = fsm - 360 * np.round((fsm - fsi) / 360)
    faixa = (fs >= 0.9e3) & (fs <= 330e3)
    f3 = (cruzamento_log(fm, dbm, -3), cruzamento_log(fs, dbs, -3))
    f90 = (cruzamento_log(fm, fsm, -90), cruzamento_log(fs, fss, -90))

    fig, (a, b, c) = plt.subplots(3, 1, figsize=(LARGURA, 5.6), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 3, 2.2], "hspace": 0.32})
    for ax, ys, ym, rotulo, titulo in ((a, dbs, dbm, "ganho (dB)", "(a) ganho"),
                                       (b, fss, fsm, "fase (°)", "(b) fase")):
        ax.plot(fs[faixa] / 1e3, ys[faixa], color=GRAY, lw=1.2, label="simulado (LTspice)")
        ax.plot(fm / 1e3, ym, "o", color=ACCENT, ms=3.5, label="medido (demodulação síncrona)")
        ax.set_ylabel(rotulo)
        ax.set_title(titulo, fontsize=8.5, loc="left")
        ax.grid(color=GRID, lw=0.4, which="major")
        ax.grid(color=GRID, lw=0.25, which="minor", alpha=0.6)
        virgula(ax, "y")
    a.axhline(-3, color=INK, ls=":", lw=0.8)
    a.text(1.1, -3.4, f"$-3$ dB: {num(round(f3[0] / 1e3, 1))} kHz medido, {num(round(f3[1] / 1e3, 1))} kHz "
           "no LTspice", fontsize=7.5, va="top", ha="left")
    a.set_ylim(-12, 1)
    a.legend(loc="lower left", bbox_to_anchor=(0.0, 0.05), frameon=False)
    b.axhline(-90, color=INK, ls=":", lw=0.8)
    b.text(1.1, -94, f"$-90$°: {num(round(f90[0] / 1e3, 1))} kHz medido, {num(round(f90[1] / 1e3, 1))} kHz "
           "no LTspice", fontsize=7.5, va="top", ha="left")
    b.set_ylim(-130, 5)
    b.set_yticks(np.arange(-120, 1, 30))
    # (c) diferença medido - simulado: ganho no eixo da esquerda, fase no da direita
    c.axhline(0, color=INK, lw=0.6)
    c.plot(fm / 1e3, dbm - dbi, "o-", color=ACCENT, ms=3, lw=0.8, label="ganho (dB, eixo da esquerda)")
    c2 = c.twinx()
    c2.plot(fm / 1e3, fsm - fsi, "s--", color=TEAL, ms=3, lw=0.8, label="fase (°, eixo da direita)")
    c.set_ylim(-0.4, 0.4)
    c2.set_ylim(-4, 4)
    c.set_ylabel("ganho (dB)", color=ACCENT)
    c2.set_ylabel("fase (°)", color=TEAL)
    c.set_title("(c) medido menos simulado", fontsize=8.5, loc="left")
    c.grid(color=GRID, lw=0.4, which="major")
    virgula(c, "y")
    virgula(c2, "y")
    h1, l1 = c.get_legend_handles_labels()
    h2, l2 = c2.get_legend_handles_labels()
    c.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, ncol=2, fontsize=7.5)
    c.set_xscale("log")
    c.set_xlim(0.9, 330)
    c.xaxis.set_major_locator(ticker.FixedLocator([1, 2, 5, 10, 20, 50, 100, 200, 300]))
    c.xaxis.set_major_formatter(ticker.FuncFormatter(num))
    c.xaxis.set_minor_formatter(ticker.NullFormatter())
    c.set_xlabel("frequência (kHz)")
    salvar(fig, "filtro_medido")

    ate90 = fm <= 95e3
    acima = fm > 100e3
    print("  filtro de reconstrução, medido (lock-in) x LTspice (.ac):")
    print(f"    -3 dB: medido {f3[0] / 1e3:.1f} kHz, LTspice {f3[1] / 1e3:.1f} kHz, fórmula "
          f"{1 / (2 * math.pi * 390 * 2.2e-9) * math.sqrt(math.sqrt(2) - 1) / 1e3:.1f} kHz; "
          f"-90°: medido {f90[0] / 1e3:.1f} kHz, LTspice {f90[1] / 1e3:.1f} kHz")
    print(f"    {fm[-1] / 1e3:.0f} kHz: medido {dbm[-1]:.2f} dB {fsm[-1]:.1f}°, LTspice {dbi[-1]:.2f} dB {fsi[-1]:.1f}°")
    print(f"    até 95 kHz: ganho {np.min(dbm[ate90] - dbi[ate90]):+.3f} a {np.max(dbm[ate90] - dbi[ate90]):+.3f} dB, "
          f"fase {np.min(fsm[ate90] - fsi[ate90]):+.2f} a {np.max(fsm[ate90] - fsi[ate90]):+.2f}°")
    print(f"    acima de 100 kHz: ganho {np.min(dbm[acima] - dbi[acima]):+.3f} a {np.max(dbm[acima] - dbi[acima]):+.3f} dB, "
          f"fase {np.min(fsm[acima] - fsi[acima]):+.2f} a {np.max(fsm[acima] - fsi[acima]):+.2f}°")
    print(f"    qualidade do ajuste senoidal: mínimo {min(med['fit1'].min(), med['fit2'].min()):.5f}; "
          f"maior inclinação da saída: {np.max(2 * np.pi * fm * med['A2']) * 1e-6:.2f} V/µs")


def correcoes() -> None:
    """Figuras das medidas complementares de 8 e 9 dez. 2026."""
    fig_bancada_estatico()
    fig_bancada_evento()
    fig_filtro_medido()


def bancada() -> None:
    senos = [medir_seno("AB", n, f) for n, f in
             [("seno_10Hz", 10), ("seno_100Hz", 100), ("seno_1kHz", 1000), ("seno_10kHz", 10000)]]
    sub = [medir_seno("subtrator", n, f) for n, f in
           [("seno_10kHz", 10000), ("seno_20kHz", 20000), ("seno_30kHz", 30000)]]
    fig_bancada_senos(senos)
    fig_bancada_formas()
    fig_bancada_cruzamento([senos[3], sub[0], sub[2]])
    fig_bancada_fft(senos[1], senos[3])
    for ponto, nome in TELAS:  # telas do osciloscópio, inteiras, para o apêndice
        shutil.copyfile(BANCADA / ponto / nome / f"{nome}.png", OUT / f"osc_{ponto.lower()}_{nome}.png")
        print(f"  figuras/osc_{ponto.lower()}_{nome}.png")
    print("  medidas (ponto, captura, f do FPGA, f ajustada, Vpp, SINAD, ENOB, THD H2-H15):")
    for s in senos + sub:
        print(f"    {s['ponto']:9s} {s['nome']:11s} {s['f_dds']:12.5f} Hz {s['f']:12.5f} Hz {s['vpp'] * 1e3:6.0f} mVpp"
              f"  {s['sinad']:5.1f} dB  {s['enob']:4.2f} bits  {s['thd']:6.1f} dBc")


def fig_modelo_dac0800():
    """Blocos do modelo comportamental do DAC0800 (analog/simulation/DAC0800.lib)."""
    fig, ax = eixo_vazio(LARGURA, 2.9, (0, 16), (0.1, 6.6))
    h = 1.3
    # referência: amplificador de transcondutância -> COMP -> I_REF
    ax.text(0.05, 5.05, "$V_{REF(+)}$, $V_{REF(-)}$\n(pinos 14 e 15)", fontsize=7.5, va="center", ha="left")
    caixa(ax, 2.6, 4.4, 2.6, h, "amplificador de\nreferência ($g_m$)", fs=7.5)
    caixa(ax, 5.8, 4.4, 2.0, h, "COMP\n$C_{int}+C_C$", fs=7.5)
    caixa(ax, 8.4, 4.4, 2.5, h, "$I_{REF}$, com\nlimite suave", fs=7.5)
    seta(ax, 2.0, 5.05, 2.6, 5.05)
    seta(ax, 5.2, 5.05, 5.8, 5.05)
    seta(ax, 7.8, 5.05, 8.4, 5.05)
    ax.annotate("", xy=(1.3, 5.6), xytext=(9.65, 5.7),
                arrowprops={"arrowstyle": "-|>", "color": GRAY, "lw": 0.8, "mutation_scale": 8,
                            "connectionstyle": "arc,angleA=90,angleB=90,armA=8,armB=8,rad=4"})
    ax.text(5.5, 6.45, "malha de referência: $V_{14} = V_{15}$, logo $I_{REF} = V_{REF}/R_{REF}$", fontsize=7,
            ha="center", va="center", color=GRAY)
    # bits: limiar -> rampa de comutação -> soma ponderada -> fontes de corrente
    ax.text(0.05, 1.55, "B1 a B8\n(pinos 5 a 12)", fontsize=7.5, va="center", ha="left")
    caixa(ax, 2.6, 0.9, 2.6, h, "limiar\n$V_{LC}$ + 1,4 V", fs=7.5)
    caixa(ax, 5.8, 0.9, 2.0, h, "rampa\nde 70 ns", fs=7.5)
    caixa(ax, 8.4, 0.9, 2.5, h, "$\\sum b_k/2^k$\n(fração do código)", fs=7.5)
    caixa(ax, 11.6, 0.9, 2.7, h, "fontes de corrente\n$I_{OUT}$ e $\\overline{I_{OUT}}$", fs=7.5)
    seta(ax, 1.9, 1.55, 2.6, 1.55)
    seta(ax, 5.2, 1.55, 5.8, 1.55, "$d_k$", dy=0.08)
    seta(ax, 7.8, 1.55, 8.4, 1.55, "$b_k$", dy=0.08)
    seta(ax, 10.9, 1.55, 11.6, 1.55)
    seta(ax, 10.9, 5.05, 12.95, 2.2, "$I_{REF}$", dy=0.1, ha="left")
    seta(ax, 14.3, 1.55, 15.9, 1.55)
    ax.text(15.1, 1.75, "pinos\n4 e 2", fontsize=7, ha="center", va="bottom")
    ax.text(12.95, 0.65, "só com o pino acima de $V^-$ + 4,5 V", fontsize=6.5, ha="center", va="top", color=GRAY)
    salvar(fig, "modelo_dac0800")


def fig_relogio_fase():
    """O acumulador de 32 bits como um relógio de um só ponteiro, para três valores de M.

    Ilustração fora de escala: o mostrador real tem 2^32 marcas e 1024 setores; aqui os setores
    aparecem como 64 traços, e os saltos do ponteiro são desenhados como pontos."""
    fig, axs = plt.subplots(1, 3, figsize=(LARGURA, 2.75))
    casos = [
        ("$M = 1$", "uma volta a cada 7 min 10 s", "2,33 mHz: o menor passo"),
        ("$M = 429\\,496$", "uma volta a cada 10 000 clocks", "1 kHz"),
        ("$M = 112\\,589\\,561$", "uma volta a cada 38 clocks", "262 kHz: a máxima"),
    ]
    for i, (ax, (m, volta, freq)) in enumerate(zip(axs, casos)):
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.55, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(patches.Circle((0, 0), 1.0, fill=False, color=INK, lw=1.0))
        for s in range(64):  # setores (endereços da tabela)
            a = np.pi / 2 - 2 * np.pi * s / 64
            r0 = 0.9 if s % 16 else 0.84
            ax.plot([r0 * np.cos(a), np.cos(a)], [r0 * np.sin(a), np.sin(a)], color=GRAY, lw=0.5)
        if i == 0:  # M = 1: em um segundo, o ponteiro anda 0,84 grau; aqui, exagerado
            ang = np.linspace(np.pi / 2, np.pi / 2 - np.radians(10), 30)
            ax.plot(1.08 * np.cos(ang), 1.08 * np.sin(ang), color=ACCENT, lw=1.6)
            ax.text(0.3, 1.1, "em 1 s: 0,84°", fontsize=7, color=ACCENT, ha="left", va="bottom")
            fim = np.pi / 2 - np.radians(10)
        elif i == 1:  # 1 kHz: cerca de 10 clocks por setor; uma lupa mostra um setor
            for k in range(160):
                a = np.pi / 2 - 2 * np.pi * k / 160
                ax.plot(0.97 * np.cos(a), 0.97 * np.sin(a), ".", color=ACCENT, ms=1.2)
            ax.add_patch(patches.FancyBboxPatch((-0.38, -0.62), 0.76, 0.26, boxstyle="round,pad=0.02,rounding_size=0.05",
                                                facecolor="white", edgecolor=INK, lw=0.7))
            for x in (-0.31, 0.31):  # as bordas de um setor, ampliado
                ax.plot([x, x], [-0.6, -0.38], color=GRAY, lw=0.8)
            for k in range(10):
                ax.plot(-0.27 + 0.06 * k, -0.49, ".", color=ACCENT, ms=3.2)
            ax.plot([0, 0], [-0.36, -0.95], color=GRAY, lw=0.5, ls=":")
            ax.text(0, -0.3, "1 setor ≈ 10 clocks", fontsize=6.5, ha="center", va="bottom", color=INK)
            fim = np.pi / 2 - 2 * np.pi * 0.08
        else:  # frequência máxima: 38 saltos por volta
            for k in range(38):
                a = np.pi / 2 - 2 * np.pi * k * 112589561 / 2**32
                ax.plot(np.cos(a), np.sin(a), "o", color=ACCENT, ms=2.6)
            fim = np.pi / 2 - 2 * np.pi * 112589561 / 2**32
        ax.annotate("", xy=(0.78 * np.cos(fim), 0.78 * np.sin(fim)), xytext=(0, 0),
                    arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.1, "mutation_scale": 8})
        ax.plot(0, 0, "o", color=INK, ms=3)
        ax.text(0, 1.22, m, fontsize=8.5, ha="center", va="bottom")
        ax.text(0, -1.12, volta, fontsize=7.5, ha="center", va="top", color=INK)
        ax.text(0, -1.33, freq, fontsize=7.5, ha="center", va="top", color=ACCENT)
    salvar(fig, "relogio_fase")


def main() -> None:
    estilo()
    OUT.mkdir(exist_ok=True)
    print("Desenhando:")
    fig_dds_blocos()
    fig_roda_fase()
    fig_relogio_fase()
    fig_modelo_dac0800()
    fig_zoh_filtro()  # substitui fig_espectros (antiga Figura 3), mantida acima mas não mais usada
    fig_sistema()
    fig_hierarquia()
    fig_out_mux_diagrama()
    fig_luts()
    fig_filtro()
    spice()
    bancada()
    correcoes()
    print("Copiando:")
    tb = ROOT / "fpga" / "testbenches" / "figuras"
    for nome in TESTBENCHES:
        shutil.copyfile(tb / f"{nome}.pdf", OUT / f"{nome}.pdf")
        print(f"  figuras/{nome}.pdf")
    for nome in RTL:
        shutil.copyfile(ROOT / "fpga" / "testbenches" / "rtl" / f"rtl_{nome}.png", OUT / f"rtl_{nome}.png")
        print(f"  figuras/rtl_{nome}.png")
    shutil.copyfile(ROOT / "GUI" / "figuras" / "interface.png", OUT / "interface.png")
    print("  figuras/interface.png")
    for orig, dest in FOTOS.items():
        shutil.copyfile(ROOT / "analog" / "figuras" / orig, OUT / dest)
        print(f"  figuras/{dest}")


if __name__ == "__main__":
    main()
