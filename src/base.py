"""Entradas e execução do DSSAT para o ensaio virtual do Ky por fase.

Reusa, somente leitura, o projeto de origem (CROPGRO_soybean_br, cópia local em ~/Python/DSSAT/calibracao_mg):
  - produtos/dados/coefficients_point_season.csv: GMR e semeadura efetivos (MODIS) e θ(GMR) por ponto-safra;
  - dados/brutos/xavier/: clima diário Xavier (BR-DWGD) por ponto, 1980–2025;
  - dados/processados/fracoes_solo_mapbiomas_soja2016.csv: frações dos 3 solos por ponto;
  - src/bs2019.py: solos, manejo, condição inicial e estação meteorológica (configuração validada lá).
A cultivar segue src/rodar_produtividade.py de lá: fenologia θ(GMR) + crescimento da BRS 284, com FL-SH e FL-LF
da Tab. S2 do MG mais próximo.
"""
import io
import shutil
import sys
import warnings
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = Path.home() / "Python" / "DSSAT" / "calibracao_mg"
sys.path.insert(0, str(ORIGEM / "src"))
import bs2019 as bs  # noqa: E402
from DSSATTools.crop import Soybean  # noqa: E402
from DSSATTools.filex import (Field, Irrigation, IrrigationEvent, Planting, SCGeneral, SCManagement,  # noqa: E402
                              SCMethods, SCOptions, SCOutputs, SimulationControls)
from DSSATTools.filex import AMIrrigation  # noqa: E402
from DSSATTools.run import DSSAT  # noqa: E402

DIR_RUN = RAIZ / ".run"            # caminho curto: o DSSAT não aceita caminhos longos
DIR_XAVIER = ORIGEM / "dados" / "brutos" / "xavier"
SOLOS = ["argiloso", "argiloarenoso", "francoarenoso"]
DIAS_ANTES, DIAS_DEPOIS = 30, 240  # janela do clima escrita no WTH em torno da semeadura

# irrigação automática do tratamento potencial: dispara com 80% da água disponível em 60 cm e repõe até 100%
AUTO = dict(imdep=60, ithrl=80, ithru=100, iroff="GS000", imeth="IR001", iramt=10, ireff=1.0)


def ponto_safras():
    d = pd.read_csv(ORIGEM / "produtos" / "dados" / "coefficients_point_season.csv")
    fr = pd.read_csv(ORIGEM / "dados" / "processados" / "fracoes_solo_mapbiomas_soja2016.csv")
    d = d.merge(fr[["lon", "lat"] + [f"f_{s}" for s in SOLOS]], on=["lon", "lat"], how="left")
    sem = d[f"f_{SOLOS[0]}"].isna()
    d.loc[sem, [f"f_{s}" for s in SOLOS]] = [0.0, 1.0, 0.0]   # como na origem: sem fração → argiloarenoso
    d["solo_dom"] = d[[f"f_{s}" for s in SOLOS]].idxmax(axis=1).str[2:]
    return d


def clima(lon, lat):
    f = DIR_XAVIER / f"xavier_no_{lon:+.2f}_{lat:+.2f}_1980_2025.csv.gz"
    return pd.read_csv(f, index_col=0, parse_dates=True).interpolate(limit=5).ffill().bfill()


def cultivar(r):
    gmr = float(r["rmg_q50"])
    c = Soybean(f"99000{int(np.clip(round(gmr), 5, 9))}")
    for k in ["csdl", "ppsen", "em-fl", "fl-sd", "sd-pm"]:
        c[k] = float(r[k])
    for k, v in bs.COEF_S2_COMUNS.items():
        c[k] = v
    for k, v in bs.ECO_S2.items():
        c["eco#"][k] = v
    c["eco#"]["r1ppo"] = float(r["r1ppo"])
    mg = min(bs.COEF_S2, key=lambda m: abs(m - gmr))
    c["fl-sh"], c["fl-lf"] = bs.COEF_S2[mg][3], bs.COEF_S2[mg][6]
    return c


def ler_tabela(txt):
    """Lê uma tabela diária do DSSAT (cabeçalho '@YEAR DOY ...') → DataFrame indexado pela data."""
    linhas = txt.splitlines()
    i = next(k for k, l in enumerate(linhas) if l.lstrip().startswith("@YEAR"))
    fim = next((k for k in range(i + 1, len(linhas)) if not linhas[k].strip() or linhas[k].lstrip().startswith("*")),
               len(linhas))
    df = pd.read_csv(io.StringIO("\n".join(linhas[i:fim]).replace("@", " ")), sep=r"\s+")
    df.index = pd.to_datetime(df.YEAR.astype(str) + df.DOY.astype(int).map("{:03d}".format), format="%Y%j")
    return df.replace(-99, np.nan)


class Rodador:
    """Um ambiente DSSAT (pasta própria) que roda um tratamento e devolve saídas diárias e o resumo."""

    def __init__(self, nome="p00"):
        pasta = DIR_RUN / nome
        shutil.rmtree(pasta, ignore_errors=True)
        DIR_RUN.mkdir(exist_ok=True)
        self.d = DSSAT(str(pasta))

    def rodar(self, r, w, solo, pdate, irrig="N", eventos=None, sem_chuva=None):
        """r: linha do ponto-safra; w: clima Xavier; irrig: 'A' automática, 'R' eventos datados, 'N' sequeiro.
        sem_chuva: (d1, d2) → chuva zerada nesses dias (abrigo virtual), inclusive."""
        sdate = pdate - timedelta(days=DIAS_ANTES)
        cl = w.loc[pd.Timestamp(sdate):pd.Timestamp(pdate + timedelta(days=DIAS_DEPOIS))].copy()
        if sem_chuva is not None:
            cl.loc[pd.Timestamp(sem_chuva[0]):pd.Timestamp(sem_chuva[1]), "pr"] = 0.0
        ws = bs.estacao(cl, r["lat"], r["lon"], elev=r["elevation_m"])
        ctrl = SimulationControls(
            general=SCGeneral(sdate=sdate, nyers=1),
            options=SCOptions(water="Y", nitro="N", symbi="N", co2="M"),
            methods=SCMethods(evapo=bs.EVAPO),
            management=SCManagement(irrig=irrig, ferti="N", harvs="M"),
            outputs=SCOutputs(grout="Y", waout="Y", caout="N", vbose="Y"),
            irrigation=AMIrrigation(**AUTO))
        campo = Field(id_field="KYBR0001", wsta=ws, id_soil=bs.perfil_solo(solo, r["lat"], r["lon"]), flob=0,
                      fldt="DR000", fldd=0, flds=0, sltx=bs.TEXTURA_DSSAT[solo], sldp=200)
        plant = Planting(pdate=pdate, ppop=bs.POPULACAO, ppoe=bs.POPULACAO, plrs=bs.ESPACAMENTO,
                         pldp=bs.PROF_SEMEADURA)
        irr = None
        if irrig == "R":
            irr = Irrigation(table=[IrrigationEvent(idate=d, irval=round(float(v), 1), irop="IR001")
                                    for d, v in eventos if v > 0.05], efir=1.0)
        self.d.run_treatment(field=campo, cultivar=cultivar(r), planting=plant,
                             initial_conditions=bs.condicoes_iniciais(solo, sdate), simulation_controls=ctrl,
                             irrigation=irr, verbose=False)
        o = self.d.output_files
        return dict(resumo=bs._ler_summary(o["Summary"]).iloc[0], cresc=ler_tabela(o["PlantGro"]),
                    agua=ler_tabela(o["SoilWat"]), et=ler_tabela(o["ET"]), arquivos=o)
