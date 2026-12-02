"""Figura do protótipo: Ky por fase nos 3 pontos (todas as safras) e a reta de um ponto-safra.

Uso: .venv/bin/python src/figura_prototipo.py [nome=prototipo]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
nome = sys.argv[1] if len(sys.argv) > 1 else "prototipo"
D = RAIZ / "resultados" / nome
ky = pd.read_csv(D / "ky.csv")
ens = pd.read_csv(D / "ensaio.csv")

FASES = ["vegetativa", "floracao", "enchimento", "maturacao"]
ROT = {"vegetativa": "Vegetativa\n(S–R1)", "floracao": "Floração\n(R1–R5)", "enchimento": "Enchimento\n(R5–R7)",
       "maturacao": "Maturação\n(R7–R8)"}
FAO = {"vegetativa": 0.2, "floracao": 0.8, "enchimento": 1.0, "maturacao": 0.2}   # FAO-33 (conferir na fonte)
CORES = ["#257de0", "#f47230", "#00b894"]                                            # séries categóricas 1–3
PONTOS = {(-54.5, -13.5): "MT (-54,5; -13,5)", (-53.5, -24.5): "PR (-53,5; -24,5)", (-52.5, -28.5): "RS (-52,5; -28,5)"}
TXT, TXT2, GRADE = "#1f1f1f", "#6b6b6b", "#e6e6e6"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})
fig, (a, b) = plt.subplots(1, 2, figsize=(17.5 / 2.54, 7.5 / 2.54), width_ratios=[1.5, 1])

# A: Ky por fase, safras como pontos, mediana como traço; FAO-33 como marca cinza
larg = 0.22
for j, ((lo, la), rot) in enumerate(PONTOS.items()):
    g = ky[(ky.lon == lo) & (ky.lat == la)]
    for i, f in enumerate(FASES):
        v = g.loc[g.fase == f, "ky"].dropna()
        x = i + (j - 1) * larg
        rng = np.random.default_rng(i * 10 + j)
        a.scatter(x + rng.uniform(-0.06, 0.06, len(v)), v, s=9, color=CORES[j], alpha=0.55, linewidths=0,
                  label=rot if i == 0 else None)
        if len(v):
            a.plot([x - 0.08, x + 0.08], [v.median()] * 2, color=TXT, lw=2, solid_capstyle="round")
for i, f in enumerate(FASES):
    a.plot([i - 0.4, i + 0.4], [FAO[f]] * 2, color=TXT2, lw=1, ls=(0, (3, 2)))
a.text(len(FASES) - 0.6, FAO["maturacao"] + 0.04, "FAO-33", color=TXT2, ha="right", fontsize=8)
a.set_xticks(range(len(FASES)), [ROT[f] for f in FASES])
a.set_ylabel("Ky da fase")
a.grid(axis="y", color=GRADE, lw=0.6)
a.set_axisbelow(True)
a.legend(frameon=False, fontsize=8, loc="upper left", handletextpad=0.2)
a.set_title("a) Ky por fase, safras 2000/01–2023/24 (traço: mediana)", loc="left", fontsize=9, color=TXT)

# B: reta de um ponto-safra (MT 2015/16)
g = ens[(ens.lon == -54.5) & (ens.lat == -13.5) & (ens.safra == 2015)]
for f, cor in zip(FASES, ["#257de0", "#f47230", "#00b894", "#f2a600"]):
    h = g[g.fase == f]
    if h.empty:
        continue
    x = np.r_[0, h.det.values]
    y = np.r_[0, h.dy.values]
    b.plot(x, y, "o", ms=4, color=cor, mec="white", mew=0.8)
    k = ky[(ky.lon == -54.5) & (ky.lat == -13.5) & (ky.safra == 2015) & (ky.fase == f)].ky
    if len(k) and pd.notna(k.iloc[0]):
        xx = np.linspace(0, x.max(), 10)
        b.plot(xx, k.iloc[0] * xx, color=cor, lw=1.5)
        b.text(x.max() + 0.02, k.iloc[0] * x.max(), f"{ROT[f].split(chr(10))[0]} {k.iloc[0]:.2f}".replace(".", ","),
               color=TXT, fontsize=7.5, va="center")
b.set_xlabel("1 − ETa/ETm da fase")
b.set_ylabel("1 − Ya/Ym")
b.set_xlim(0, 1.25)
b.set_ylim(0, 1)
b.grid(color=GRADE, lw=0.6)
b.set_axisbelow(True)
b.set_title("b) MT, safra 2015/16", loc="left", fontsize=9, color=TXT)

fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(D / f"fig_prototipo.{ext}", dpi=300)
print(ky.groupby(["lat", "fase"]).ky.describe()[["count", "25%", "50%", "75%"]].round(2).to_string())
print(ky.groupby("fase")[["r2", "det_max"]].median().round(2).to_string())
