"""Prepare compact, public data files used by the GitHub Pages site."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = Path(__file__).resolve().parent / "data"
PHASES = ("vegetativa", "floracao", "enchimento", "maturacao")


def parse_summary(value: str) -> dict[str, float | None]:
    numbers = re.findall(r"-?\d+(?:,\d+)?", value)
    parsed = [float(number.replace(",", ".")) for number in numbers]
    if not parsed:
        return {"mediana": None, "q1": None, "q3": None}
    return {
        "mediana": parsed[0],
        "q1": parsed[1] if len(parsed) > 1 else None,
        "q3": parsed[2] if len(parsed) > 2 else None,
    }


def build_points() -> tuple[int, int, int]:
    source = ROOT / "resultados/nacional_dom/ky.csv"
    target = DATA / "ky.csv"
    fields = ("lon", "lat", "safra", "fase", "ky", "solo", "r2")
    with source.open(encoding="utf-8", newline="") as src, target.open(
        "w", encoding="utf-8", newline=""
    ) as dst:
        reader = csv.DictReader(src)
        writer = csv.DictWriter(dst, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        rows = years = set()
        coordinates = set()
        for row in reader:
            writer.writerow({field: row[field] for field in fields})
            rows.add((row["lon"], row["lat"], row["safra"], row["fase"]))
            years.add(row["safra"])
            coordinates.add((row["lon"], row["lat"]))
    return len(rows), len(coordinates), len(years)


def read_grouped_table(path: Path, label: str) -> list[dict[str, object]]:
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        output = []
        for row in rows:
            output.append(
                {
                    label: row[label],
                    **{phase: parse_summary(row[phase]) for phase in PHASES},
                }
            )
    return output


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    row_count, point_count, year_count = build_points()
    summary = {
        "rows": row_count,
        "points": point_count,
        "years": year_count,
        "regions": read_grouped_table(
            ROOT / "resultados/nacional_dom/tabela_ky_regiao.csv", "region"
        ),
        "soils": read_grouped_table(
            ROOT / "resultados/nacional_dom/tabela_ky_solo.csv", "solo"
        ),
    }
    (DATA / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
