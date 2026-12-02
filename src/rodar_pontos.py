"""Roda o ensaio virtual do Ky por fase em pontos × safras, em paralelo (um ambiente DSSAT por processo).

Uso: .venv/bin/python src/rodar_pontos.py NOME_SAIDA [n_processos] [lon,lat lon,lat ...]
     sem pontos: todos os 224. Solo: o dominante do ponto (por enquanto).
Saída: resultados/<NOME>/sim/<lon>_<lat>_<safra>.csv, depois resultados/<NOME>/ensaio.csv e ky.csv.
"""
import os
import sys
import time
from multiprocessing import current_process, get_context
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import base as b  # noqa: E402
import ensaio as en  # noqa: E402

R = None
DIR = None


def _ini(dir_saida):
    global R, DIR
    DIR = dir_saida
    R = b.Rodador(f"k{current_process()._identity[0]:02d}")


def tarefa(r):
    f = DIR / "sim" / f"{r['lon']:+.1f}_{r['lat']:+.1f}_{int(r['season_start_year'])}.csv"
    if f.exists():
        return "pulado"
    try:
        t = en.ky_ponto_safra(R, r, b.clima(r["lon"], r["lat"]), r["solo_dom"])
        t.to_csv(f, index=False)
        return "ok"
    except Exception as e:  # noqa: BLE001
        return f"erro {r['lon']},{r['lat']},{r['season_start_year']}: {str(e)[:80]}"


if __name__ == "__main__":
    nome = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else os.cpu_count()
    d = b.ponto_safras()
    if len(sys.argv) > 3:
        pts = [tuple(map(float, p.split(","))) for p in sys.argv[3:]]
        d = d[[(lo, la) in pts for lo, la in zip(d.lon, d.lat)]]
    dir_saida = b.RAIZ / "resultados" / nome
    (dir_saida / "sim").mkdir(parents=True, exist_ok=True)
    lista = d.to_dict("records")
    print(f"{len(lista)} ponto-safras, {n} processos", flush=True)
    t0 = time.time()
    with get_context("fork").Pool(n, initializer=_ini, initargs=(dir_saida,)) as pool:
        for k, s in enumerate(pool.imap_unordered(tarefa, lista), 1):
            if s.startswith("erro"):
                print(s, flush=True)
            if k % 10 == 0:
                print(f"{k}/{len(lista)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    t = pd.concat([pd.read_csv(f) for f in sorted((dir_saida / "sim").glob("*.csv"))])
    t.to_csv(dir_saida / "ensaio.csv", index=False)
    en.ajustar_ky(t).to_csv(dir_saida / "ky.csv", index=False)
    print(f"fim: {(time.time() - t0) / 60:.1f} min", flush=True)
