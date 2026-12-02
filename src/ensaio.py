"""Ensaio virtual do Ky por fase num ponto-safra (DSSAT CROPGRO-Soybean via DSSATTools).

1. Potencial (P): irrigação automática sem estresse (WSPD = WSGD = 0 no ciclo). Dá Ym, as datas dos estádios
   (GSTD do PlantGro) e a ET diária máxima (ETAA de P = ETm).
2. Déficit na fase i, nível r: até a véspera da fase, a irrigação de P (eventos datados, mesmo estado do solo);
   na fase, chuva zerada (abrigo virtual) e irrigação diária r × ETm_P; no dia seguinte ao fim da fase, recarga
   do perfil até a água de P naquele dia; depois, a irrigação de P mais reposição diária da ETm (mantém sem estresse).
3. Ky_i: inclinação, pela origem, de 1 − Ya/Ym contra 1 − ETa_i/ETm_i nos níveis r.
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd

import base as b

FASES = {  # nome: (estádio inicial, estádio final) pelo GSTD do CROPGRO; "S" = semeadura
    "vegetativa": ("S", 1),
    "floracao": (1, 5),      # R1–R5: floração e formação de vagens (R3–R5 sozinho, ~8 d, não gera déficit de ET)
    "enchimento": (5, 7),
    "maturacao": (7, 8),
}
NIVEIS = (0.0, 0.25, 0.5, 0.75)
AUTO_P = dict(imdep=15, ithrl=95, ithru=100, iramt=5)


def estadios(cresc, pdate):
    g = cresc.GSTD
    e = {"S": pd.Timestamp(pdate)}
    for k in (1, 3, 5, 7, 8):
        ok = g.index[g >= k]
        e[k] = ok[0] if len(ok) else pd.NaT
    return e


def janela(e, fase):
    a, z = FASES[fase]
    if pd.isna(e[a]) or pd.isna(e[z]):
        return None
    return e[a], e[z] - pd.Timedelta(days=1)          # do início do estádio a à véspera do estádio z


def eventos_de(agua):
    irr = agua.IRRC.diff().fillna(agua.IRRC.iloc[0])
    return [(d.date(), v) for d, v in irr.items() if v > 0.05]


def potencial(R, r, w, solo, pdate):
    b.AUTO.update(AUTO_P)
    o = R.rodar(r, w, solo, pdate, irrig="A")
    return o


def deficit(R, r, w, solo, pdate, P, d1, d2, nivel):
    ev_p = eventos_de(P["agua"])
    etm = P["et"].ETAA
    antes = [(d, v) for d, v in ev_p if pd.Timestamp(d) < d1]
    dentro = [(d.date(), nivel * v) for d, v in etm.loc[d1:d2].items()] if nivel > 0 else []
    # 1ª passada: só até o fim da janela, para medir a água que falta no perfil
    o1 = R.rodar(r, w, solo, pdate, irrig="R", eventos=antes + dentro, sem_chuva=(d1, d2))
    falta = max(float(P["agua"].SWTD.get(d2, np.nan) - o1["agua"].SWTD.get(d2, np.nan)), 0.0)   # SWTD em mm
    # recarga em parcelas de até 60 mm nos dias seguintes ao fim da janela, somadas à ETm do dia
    rec = {}
    resto, k = falta, 1
    while resto > 0.05:
        rec[(d2 + pd.Timedelta(days=k)).date()] = min(resto, 60.0)
        resto -= 60.0
        k += 1
    depois = [(d.date(), v + rec.get(d.date(), 0.0)) for d, v in etm.loc[d2 + pd.Timedelta(days=1):].items()]
    o = R.rodar(r, w, solo, pdate, irrig="R", eventos=antes + dentro + depois, sem_chuva=(d1, d2))
    return o, falta


def ky_ponto_safra(R, r, w, solo):
    pdate = date.fromisoformat(r["sowing_date"])
    P = potencial(R, r, w, solo, pdate)
    e = estadios(P["cresc"], pdate)
    ym, etm = float(P["resumo"].HWAM), P["et"].ETAA
    estr_p = float(P["cresc"][["WSPD", "WSGD"]].max().max())
    linhas = []
    for fase in FASES:
        jan = janela(e, fase)
        if jan is None:
            continue
        d1, d2 = jan
        etm_i = float(etm.loc[d1:d2].sum())
        for nivel in NIVEIS:
            o, falta = deficit(R, r, w, solo, pdate, P, d1, d2, nivel)
            c = o["cresc"]
            # estresse fora da janela além do que o potencial já tem nos mesmos dias (o potencial pode ter 1–2 dias de
            # WSGD por demanda atmosférica em solo arenoso, que nenhuma irrigação remove; isso se cancela no Ky)
            ex = (c[["WSPD", "WSGD"]] - P["cresc"][["WSPD", "WSGD"]].reindex(c.index).fillna(0)).max(axis=1)
            fora = ex[(ex.index < d1) | (ex.index > d2 + pd.Timedelta(days=3))].max()
            linhas.append(dict(
                lon=r["lon"], lat=r["lat"], safra=int(r["season_start_year"]), gmr=r["rmg_q50"], solo=solo,
                semeadura=pdate.isoformat(), fase=fase, inicio=d1.date().isoformat(), fim=d2.date().isoformat(),
                dias=(d2 - d1).days + 1, nivel=nivel, ym=ym, ya=float(o["resumo"].HWAM),
                etm_i=etm_i, eta_i=float(o["et"].ETAA.loc[d1:d2].sum()),
                etm_ciclo=float(etm.sum()), eta_ciclo=float(o["et"].ETAA.sum()),
                chuva_excluida=float(w.pr.loc[d1:d2].sum()), recarga_mm=falta,
                estresse_p=estr_p, estresse_fora=float(fora),
                estresse_dentro=float(c.loc[d1:d2, ["WSPD", "WSGD"]].max().max()),
                r7_p=e[7].date().isoformat() if pd.notna(e[7]) else None,
                mdat=o["resumo"].MDAT))
    t = pd.DataFrame(linhas)
    t["dy"] = 1 - t.ya / t.ym
    t["det"] = 1 - t.eta_i / t.etm_i
    return t


def ajustar_ky(t, min_det=0.02):
    """Ky pela origem por ponto-safra-fase; inclui o ponto (0, 0) implícito do potencial."""
    def f(g):
        x, y = g.det.values, g.dy.values
        ok = x > min_det
        if ok.sum() < 2:
            return pd.Series(dict(ky=np.nan, r2=np.nan, det_max=x.max(), dy_max=y.max(), n=ok.sum()))
        x, y = x[ok], y[ok]
        ky = float((x * y).sum() / (x * x).sum())
        res = y - ky * x
        r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum() if len(y) > 2 else np.nan
        return pd.Series(dict(ky=ky, r2=r2, det_max=x.max(), dy_max=y.max(), n=ok.sum()))
    return t.groupby(["lon", "lat", "safra", "solo", "fase"]).apply(f).reset_index()
