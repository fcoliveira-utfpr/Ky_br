"""Figuras do artigo (formato Agrometeoros: 8,5 ou 17,5 cm de largura, 300 dpi, vírgula decimal).

Lê o que já terminou em resultados/<nome>/sim/ (pode rodar com a rodada nacional em andamento).
Uso: .venv/bin/python src/figuras.py [nome=nacional_dom]

fig1_esquema   ensaio virtual num ponto-safra: chuva, irrigação, água no solo e fases (roda o DSSAT 3 vezes)
fig2_mapas     mediana do Ky por fase nos pontos
fig3_regioes   Ky por fase e região × FAO-33 e Farias et al. (2024)
fig4_reta      1 − Ya/Ym × 1 − ETa/ETm: todos os ponto-safras por fase
"""
import json
import sys
from datetime import date
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon

sys.path.insert(0, str(Path(__file__).parent))
import base as b  # noqa: E402
import ensaio as en  # noqa: E402

nome = sys.argv[1] if len(sys.argv) > 1 else "nacional_dom"
D = b.RAIZ / "resultados" / nome
OUT = b.RAIZ / "figuras"
OUT.mkdir(exist_ok=True)
CM = 1 / 2.54

FASES = ["vegetativa", "floracao", "enchimento", "maturacao"]
ROT = {"vegetativa": "Vegetativa (S-R1)", "floracao": "Floração (R1-R5)", "enchimento": "Enchimento (R5-R7)",
       "maturacao": "Maturação (R7-R8)"}
FAO = {"vegetativa": 0.2, "floracao": 0.8, "enchimento": 1.0, "maturacao": 0.2}        # FAO-33: CONFERIR NA FONTE
FARIAS = {"vegetativa": 0.12, "floracao": 0.36, "enchimento": 0.57}                    # Farias et al. (2024)
REGIOES = ["RS/SC", "PR/SP/MS", "GO/MG/DF/norte MS", "MT/RO/Norte", "MATOPIBA"]
TXT, TXT2, GRADE, FUNDO_UF = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#f2f2f2"
AZUL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]   # rampa sequencial
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]                           # categóricas, ordem fixa

mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": TXT2,
                     "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.formatter.use_locale": False, "savefig.dpi": 300})


def virgula(ax, eixos="y", casas=1):
    fmt = mpl.ticker.FuncFormatter(lambda v, _: f"{v:.{casas}f}".replace(".", ","))
    if "x" in eixos:
        ax.xaxis.set_major_formatter(fmt)
    if "y" in eixos:
        ax.yaxis.set_major_formatter(fmt)


def salvar(fig, nome_fig):
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{nome_fig}.{ext}", bbox_inches="tight")
    plt.close(fig)
    print("ok", nome_fig)


def dados():
    fs = sorted((D / "sim").glob("*.csv"))
    ens = pd.concat([pd.read_csv(f) for f in fs])
    ky = en.ajustar_ky(ens)
    reg = b.ponto_safras()[["lon", "lat", "region"]].drop_duplicates(["lon", "lat"])
    ky = ky.merge(reg, on=["lon", "lat"], how="left")
    ens = ens.merge(reg, on=["lon", "lat"], how="left")
    print(f"{ens[['lon', 'lat', 'safra']].drop_duplicates().shape[0]} ponto-safras, "
          f"{ky[['lon', 'lat']].drop_duplicates().shape[0]} pontos")
    return ens, ky


def ufs():
    g = json.load(open(b.ORIGEM / "dados" / "processados" / "brasil_ufs_gaul.geojson"))
    polys = []
    def add(geo):
        if geo["type"] == "GeometryCollection":
            for gg in geo["geometries"]:
                add(gg)
        elif geo["type"] in ("Polygon", "MultiPolygon"):
            partes = [geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]
            for p in partes:
                polys.append(Polygon(np.array(p[0]), closed=True))
    for f in g["features"]:
        add(f["geometry"])
    return polys


# ── Figura 1: esquema do ensaio virtual ──────────────────────────────────────────────────────
def fig1(lon=-54.5, lat=-13.5, safra=2015, fase="enchimento"):
    d = b.ponto_safras()
    r = d[(d.lon == lon) & (d.lat == lat) & (d.season_start_year == safra)].iloc[0]
    w = b.clima(lon, lat)
    R = b.Rodador("fig")
    pdate = date.fromisoformat(r["sowing_date"])
    P = en.potencial(R, r, w, r["solo_dom"], pdate)
    e = en.estadios(P["cresc"], pdate)
    d1, d2 = en.janela(e, fase)
    D0, _ = en.deficit(R, r, w, r["solo_dom"], pdate, P, d1, d2, 0.0)
    D50, _ = en.deficit(R, r, w, r["solo_dom"], pdate, P, d1, d2, 0.5)
    ini, fim = pd.Timestamp(pdate), P["cresc"].index[-1]

    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(17.5 * CM, 11 * CM), sharex=True,
                                     height_ratios=[1, 1.3, 1.1])
    # fases ao fundo
    lim = [ini] + [e[k] for k in (1, 5, 7, 8)]
    for ax in (a1, a2, a3):
        for k, (x0, x1) in enumerate(zip(lim[:-1], lim[1:])):
            if k % 2 == 0:
                ax.axvspan(x0, x1, color="#f5f5f5", lw=0, zorder=0)
        ax.axvspan(d1, d2 + pd.Timedelta(days=1), color="#fde6d8", lw=0, zorder=0)
        ax.grid(axis="y", color=GRADE, lw=0.5)
    for k, f in enumerate(FASES):
        x0, x1 = lim[k], lim[k + 1]
        a1.text(x0 + (x1 - x0) / 2, 1.02, ROT[f].replace(" (", "\n("), transform=a1.get_xaxis_transform(),
                ha="center", va="bottom", fontsize=7, color=TXT2)
    # chuva e irrigação
    chuva = w.pr.loc[ini:fim]
    a1.bar(chuva.index, chuva.values, width=0.8, color=AZUL[3], label="Chuva")
    a1.bar(chuva.loc[d1:d2].index, chuva.loc[d1:d2].values, width=0.8, color="white", edgecolor=AZUL[3],
           lw=0.5, hatch="////", label="Chuva excluída (abrigo)")
    irr = D0["agua"].IRRC.diff().loc[ini:fim]
    a1.bar(irr.index, -irr.values, width=0.8, color=CAT[2], label="Irrigação (déficit 0%)")
    a1.axhline(0, color=TXT2, lw=0.5)
    a1.set_ylabel("mm/dia")
    a1.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{abs(v):.0f}"))
    a1.legend(frameon=False, ncol=3, fontsize=7, loc="lower left", bbox_to_anchor=(0, -0.05))
    # água no solo
    for o, rot, cor, ls in [(P, "Potencial", TXT, "-"), (D50, "Déficit 50% da ETm", CAT[1], (0, (4, 2))),
                            (D0, "Déficit 0% da ETm", CAT[1], "-")]:
        s = o["agua"].SWTD.loc[ini:fim]
        a2.plot(s.index, s.values, color=cor, lw=1.6 if ls == "-" else 1.2, ls=ls, label=rot)
    a2.set_ylabel("Água no solo (mm)")
    y0, y1 = a2.get_ylim()
    a2.set_ylim(y0 - 0.12 * (y1 - y0), y1)        # espaço para a legenda em uma linha, abaixo das curvas
    a2.legend(frameon=False, fontsize=7, loc="lower left", ncol=3)
    # ET diária
    for o, rot, cor, ls in [(P, "ETm", TXT, "-"), (D50, "ETa, 50%", CAT[1], (0, (4, 2))), (D0, "ETa, 0%", CAT[1], "-")]:
        s = o["et"].ETAA.loc[ini:fim].rolling(3, center=True, min_periods=1).mean()
        a3.plot(s.index, s.values, color=cor, lw=1.6 if ls == "-" else 1.2, ls=ls, label=rot)
    a3.set_ylabel("ET (mm/dia)")
    ym, y0, y50 = (float(o["resumo"].HWAM) for o in (P, D0, D50))
    a3.text(0.99, 0.95, f"Produtividade (kg/ha): potencial {ym:.0f}; 50% {y50:.0f}; 0% {y0:.0f}",
            transform=a3.transAxes, ha="right", va="top", fontsize=7, color=TXT)
    a3.legend(frameon=False, fontsize=7, loc="lower left", ncol=3)
    a3.xaxis.set_major_formatter(mpl.dates.DateFormatter("%d/%m"))
    fig.align_ylabels()
    fig.tight_layout(h_pad=0.6)
    salvar(fig, "fig1_esquema")


# ── Figura 2: mapas da mediana do Ky por fase ───────────────────────────────────────────────
def fig2(ky):
    med = ky.groupby(["lon", "lat", "fase"]).ky.median().reset_index()
    polys = ufs()
    # escala própria por fase (7 classes da rampa azul); valores fora da faixa vão para a classe extrema
    LIM = {"vegetativa": np.arange(0.10, 0.46, 0.05), "floracao": np.arange(0.55, 1.26, 0.10),
           "enchimento": np.arange(1.20, 1.56, 0.05), "maturacao": np.arange(0.0, 0.29, 0.04)}
    cmap = mpl.colors.ListedColormap(AZUL)
    fig, axs = plt.subplots(1, 4, figsize=(17.5 * CM, 7.4 * CM))
    for ax, f in zip(axs, FASES):
        lim = LIM[f]
        norm = mpl.colors.BoundaryNorm(lim, cmap.N)
        ax.add_collection(PatchCollection(polys, facecolor=FUNDO_UF, edgecolor="#bdbdbd", lw=0.3))
        g = med[med.fase == f]
        ax.scatter(g.lon, g.lat, c=g.ky.clip(lim[0], lim[-1] - 1e-6), cmap=cmap, norm=norm, s=11, marker="s",
                   linewidths=0)
        ax.set_xlim(-74, -34)
        ax.set_ylim(-34, 6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(ROT[f].replace(" (", "\n(") + f"\nFAO-33: {FAO[f]:.1f}".replace(".", ","), fontsize=8,
                     color=TXT)
        cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, orientation="horizontal",
                          fraction=0.06, pad=0.02, ticks=lim[::2])
        cb.ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
        cb.ax.tick_params(labelsize=6.5)
        cb.outline.set_visible(False)
    fig.text(0.5, 0.0, "Ky da fase (mediana entre safras; escala própria por fase)", ha="center", fontsize=8,
             color=TXT)
    salvar(fig, "fig2_mapas")


# ── Figura 3: Ky por fase e região ──────────────────────────────────────────────────────────
def fig3(ky):
    regs = [r for r in REGIOES if r in set(ky.region)]
    fig, ax = plt.subplots(figsize=(17.5 * CM, 7.5 * CM))
    larg = 0.8 / len(regs)
    for j, rg in enumerate(regs):
        for i, f in enumerate(FASES):
            v = ky[(ky.region == rg) & (ky.fase == f)].ky.dropna()
            if v.empty:
                continue
            x = i + (j - (len(regs) - 1) / 2) * larg
            q = v.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
            ax.plot([x, x], [q[0.05], q[0.95]], color=CAT[j], lw=1)
            ax.add_patch(mpl.patches.FancyBboxPatch((x - larg * 0.32, q[0.25]), larg * 0.64, q[0.75] - q[0.25],
                                                    boxstyle="round,pad=0,rounding_size=0.02", color=CAT[j],
                                                    alpha=0.85, lw=0))
            ax.plot([x - larg * 0.32, x + larg * 0.32], [q[0.5]] * 2, color="white", lw=1.5)
        ax.plot([], [], color=CAT[j], lw=6, label=f"{rg} (n = {ky[(ky.region == rg)][['lon', 'lat', 'safra']].drop_duplicates().shape[0]})")
    for i, f in enumerate(FASES):
        ax.plot([i - 0.45, i + 0.45], [FAO[f]] * 2, color=TXT, lw=1, ls=(0, (3, 2)), zorder=5)
        if f in FARIAS:
            ax.plot(i + 0.47, FARIAS[f], marker="D", color=TXT, ms=4, zorder=5, ls="")
    ax.plot([], [], color=TXT, lw=1, ls=(0, (3, 2)), label="FAO-33")
    ax.plot([], [], color=TXT, marker="D", ms=4, ls="", label="Farias et al. (2024), Cerrado")
    ax.set_xticks(range(len(FASES)), [ROT[f] for f in FASES])
    ax.set_xlim(-0.55, len(FASES) - 0.4)
    ax.set_ylabel("Ky da fase")
    virgula(ax, "y", 2)
    ax.grid(axis="y", color=GRADE, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    ax.text(1, 1.02, "caixa: quartis; linha: percentis 5 a 95; traço branco: mediana", transform=ax.transAxes,
            ha="right", fontsize=6.5, color=TXT2)
    salvar(fig, "fig3_regioes")


# ── Figura 4: resposta relativa (todas as rodadas) ──────────────────────────────────────────
def fig4(ens, ky):
    fig, axs = plt.subplots(1, 4, figsize=(17.5 * CM, 5.4 * CM), sharey=True)
    for ax, f, cor in zip(axs, FASES, CAT):
        g = ens[ens.fase == f]
        ax.scatter(g.det, g.dy, s=2, color=cor, alpha=0.15, linewidths=0, rasterized=True)
        k = ky[ky.fase == f].ky.median()
        xx = np.linspace(0, 1, 10)
        ax.plot(xx, k * xx, color=TXT, lw=1.2, label=f"mediana {k:.2f}".replace(".", ","))
        ax.plot(xx, FAO[f] * xx, color=TXT2, lw=1, ls=(0, (3, 2)), label="FAO-33")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_aspect("equal")
        ax.set_title(ROT[f], fontsize=8, color=TXT)
        ax.set_xlabel("1 − ETa/ETm")
        virgula(ax, "xy", 1)
        ax.grid(color=GRADE, lw=0.5)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=6.5, loc="upper left", handlelength=1.5)
    axs[0].set_ylabel("1 − Ya/Ym")
    fig.tight_layout(w_pad=0.6)
    salvar(fig, "fig4_reta")


# ── Figura 5: Ky conforme a intensidade do déficit (P3) ─────────────────────────────────────
def fig5(ens):
    e = ens[ens.det > 0.02].copy()
    e["k"] = e.dy / e.det
    niveis = sorted(e.nivel.unique())
    fig, ax = plt.subplots(figsize=(8.5 * CM, 6.5 * CM))
    for f, cor in zip(FASES[:3], CAT):
        g = e[e.fase == f].groupby("nivel").k
        m, q1, q3 = g.median(), g.quantile(0.25), g.quantile(0.75)
        x = [100 * n for n in m.index]
        ax.fill_between(x, q1.values, q3.values, color=cor, alpha=0.18, lw=0)
        ax.plot(x, m.values, "-o", color=cor, lw=2, ms=4, mec="white", mew=0.8, label=ROT[f])
    ax.set_xticks([100 * n for n in niveis])
    ax.set_xlabel("Reposição da ETm na fase (%)")
    ax.set_ylabel("Ky (1 − Ya/Ym)/(1 − ETa/ETm)")
    virgula(ax, "y", 1)
    ax.grid(axis="y", color=GRADE, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
    salvar(fig, "fig5_intensidade")


if __name__ == "__main__":
    ens, ky = dados()
    ky.to_csv(OUT / "ky_parcial.csv", index=False)
    fig2(ky)
    fig3(ky)
    fig4(ens, ky)
    fig5(ens)
    if "--sem-fig1" not in sys.argv:
        fig1()
