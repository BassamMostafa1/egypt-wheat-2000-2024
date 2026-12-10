"""
Egypt's wheat output, 2000-2024: how much came from more land, how much from higher yields?

Data: FAOSTAT, Crops and livestock products (QCL), bulk download
      Production_Crops_Livestock_E_All_Data_(Normalized).zip
      Item 15 "Wheat"; elements 5312 Area harvested (ha), 5510 Production (t), 5412 Yield (kg/ha).
      Areas: 59 Egypt, 5000 World, 5103 Northern Africa.

Run:  python analysis.py                       (downloads the bulk file on first run, ~34 MB)
      python analysis.py --zip path/to/qcl.zip (use a copy you already have)
"""

import argparse
import csv
import io
import os
import sys
import urllib.request
import zipfile
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BULK_URL = ("https://bulks-faostat.fao.org/production/"
            "Production_Crops_Livestock_E_All_Data_(Normalized).zip")
NORMALIZED_NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"
CACHE_ZIP = "qcl_bulk.zip"

ITEM_CODE = "15"                                  # Wheat
ELEMENT_CODES = {"5312": "area_ha", "5510": "production_t", "5412": "yield_kg_ha"}
AREAS = {"59": "Egypt", "5000": "World", "5103": "Northern Africa"}

FIRST_YEAR, LAST_YEAR = 2000, 2024
BASE_YEARS = (2010, 2012)                         # 3-year average, start of the comparison
END_YEARS = (2022, 2024)                          # 3-year average, end of the comparison


def download_bulk(dest=CACHE_ZIP):
    if os.path.exists(dest):
        print("using cached " + dest)
        return dest
    print("downloading " + BULK_URL)
    req = urllib.request.Request(BULK_URL, headers={"User-Agent": "egypt-wheat-analysis/1.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def extract_series(zip_path):
    """Stream the 500+ MB normalized CSV and keep only the rows we need."""
    rows = []
    with zipfile.ZipFile(zip_path) as z:
        with z.open(NORMALIZED_NAME) as raw:
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig"))
            for row in reader:
                if row["Item Code"] != ITEM_CODE:
                    continue
                if row["Area Code"] not in AREAS:
                    continue
                if row["Element Code"] not in ELEMENT_CODES:
                    continue
                year = int(row["Year"])
                if not (FIRST_YEAR <= year <= LAST_YEAR):
                    continue
                rows.append({
                    "area": AREAS[row["Area Code"]],
                    "area_code": row["Area Code"],
                    "year": year,
                    "element": ELEMENT_CODES[row["Element Code"]],
                    "element_code": row["Element Code"],
                    "unit": row["Unit"],
                    "value": float(row["Value"]) if row["Value"] not in ("", "nan") else np.nan,
                    "flag": row["Flag"],
                })
    return pd.DataFrame(rows)


def build_tables(long_df):
    flags = (long_df[long_df.area == "Egypt"]
             .pivot_table(index="year", columns="element", values="flag", aggfunc="first"))
    wide = (long_df.pivot_table(index=["area", "year"], columns="element", values="value")
            .reset_index())
    egypt = wide[wide.area == "Egypt"].set_index("year").sort_index()
    egypt = egypt.join(flags.rename(columns=lambda c: "flag_" + c))
    world = wide[wide.area == "World"].set_index("year").sort_index()
    north = wide[wide.area == "Northern Africa"].set_index("year").sort_index()
    return egypt, world, north


def decomposition(egypt):
    def avg(series, years):
        return series.loc[years[0]:years[1]].mean()

    prod0, prod1 = avg(egypt.production_t, BASE_YEARS), avg(egypt.production_t, END_YEARS)
    area0, area1 = avg(egypt.area_ha, BASE_YEARS), avg(egypt.area_ha, END_YEARS)
    yld0, yld1 = avg(egypt.yield_kg_ha, BASE_YEARS), avg(egypt.yield_kg_ha, END_YEARS)

    d_prod = 100 * np.log(prod1 / prod0)
    d_area = 100 * np.log(area1 / area0)
    d_yld = 100 * np.log(yld1 / yld0)
    return {
        "prod0": prod0, "prod1": prod1, "area0": area0, "area1": area1,
        "yld0": yld0, "yld1": yld1,
        "d_prod": d_prod, "d_area": d_area, "d_yld": d_yld,
        "pct_prod": 100 * (prod1 / prod0 - 1),
        "share_area": d_area / d_prod if d_prod else np.nan,
    }


def chart_trends(egypt, world, north, out):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.0))

    ax1.plot(egypt.index, egypt.production_t / 1e6, color="#1b5e20", lw=2.2,
             marker="o", ms=3, label="Production (million tonnes)")
    ax1.set_ylabel("Wheat production (million tonnes)", color="#1b5e20")
    ax1.tick_params(axis="y", labelcolor="#1b5e20")
    ax1.set_xlabel("Year")
    ax1.set_ylim(5.5, 10.5)
    ax1.grid(alpha=0.25)

    ax1b = ax1.twinx()
    ax1b.plot(egypt.index, egypt.area_ha / 1e6, color="#8d6e63", lw=1.8,
              ls="--", label="Area harvested (million ha)")
    ax1b.set_ylabel("Area harvested (million hectares)", color="#8d6e63")
    ax1b.tick_params(axis="y", labelcolor="#8d6e63")
    ax1b.set_ylim(0.9, 1.7)

    lines = ax1.get_lines() + ax1b.get_lines()
    ax1.legend(lines, [l.get_label() for l in lines], loc="upper left", frameon=False, fontsize=9)
    ax1.set_title("Egypt: wheat production and harvested area", fontsize=11, loc="left")

    ax2.plot(egypt.index, egypt.yield_kg_ha / 1000, color="#1b5e20", lw=2.2,
             marker="o", ms=3, label="Egypt")
    ax2.plot(world.index, world.yield_kg_ha / 1000, color="#546e7a", lw=1.8, label="World")
    ax2.plot(north.index, north.yield_kg_ha / 1000, color="#ef6c00", lw=1.8,
             label="Northern Africa")
    ax2.set_ylabel("Yield (tonnes per hectare)")
    ax2.set_xlabel("Year")
    ax2.grid(alpha=0.25)
    ax2.legend(frameon=False, fontsize=9, loc="center right")
    ax2.set_title("Wheat yield: Egypt against the world and its region", fontsize=11, loc="left")

    fig.suptitle("FAOSTAT / Crops and livestock products (QCL), item: wheat, 2000-2024",
                 fontsize=9, color="#555555", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out, dpi=200)
    fig.savefig(out.replace(".png", ".svg"))
    plt.close(fig)


def chart_decomposition(dec, out):
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    labels = ["Production\n{:+.1f} log points (= {:+.1f}%)".format(dec["d_prod"], dec["pct_prod"]),
              "of which: harvested area\n{:+.1f} log points".format(dec["d_area"]),
              "of which: yield per hectare\n{:+.1f} log points".format(dec["d_yld"])]
    values = [dec["d_prod"], dec["d_area"], dec["d_yld"]]
    colors = ["#1b5e20", "#8d6e63", "#2e7d32"]
    bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.55)
    for bar, v in zip(bars, values[::-1]):
        ax.text(v + 0.25, bar.get_y() + bar.get_height() / 2, "{:.1f}".format(v),
                va="center", fontsize=9)
    ax.set_xlim(0, max(values) * 1.2)
    ax.set_xlabel("Change in log points, 2010-12 average to 2022-24 average")
    ax.grid(axis="x", alpha=0.25)
    ax.set_title("Where Egypt's extra wheat came from\n"
                 "(log change is additive: area + yield = production)",
                 fontsize=11, loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01,
             "Source: FAOSTAT, Crops and livestock products (QCL), item 15 wheat, "
             "elements 5312/5510/5412. Three-year averages, 2010-2012 and 2022-2024.",
             fontsize=7, color="#555555")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(out, dpi=200)
    fig.savefig(out.replace(".png", ".svg"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=None, help="path to a FAOSTAT QCL bulk zip already on disk")
    args = ap.parse_args()

    zip_path = args.zip or download_bulk()
    long_df = extract_series(zip_path)
    egypt, world, north = build_tables(long_df)

    os.makedirs("data", exist_ok=True)
    os.makedirs("charts", exist_ok=True)

    cleaned = egypt[["area_ha", "production_t", "yield_kg_ha",
                     "flag_area_ha", "flag_production_t", "flag_yield_kg_ha"]].copy()
    cleaned["world_yield_kg_ha"] = world["yield_kg_ha"]
    cleaned["northern_africa_yield_kg_ha"] = north["yield_kg_ha"]
    cleaned.index.name = "year"
    cleaned.to_csv("data/egypt_wheat_faostat_qcl.csv", float_format="%.2f")

    dec = decomposition(egypt)
    chart_trends(egypt, world, north, "charts/fig1_egypt_wheat_trends.png")
    chart_decomposition(dec, "charts/fig2_growth_decomposition.png")

    print("extracted " + date.today().isoformat())
    print("Egypt wheat, 2010-12 average: {:.2f} Mt on {:.2f} M ha, {:.2f} t/ha".format(
        dec["prod0"] / 1e6, dec["area0"] / 1e6, dec["yld0"] / 1000))
    print("Egypt wheat, 2022-24 average: {:.2f} Mt on {:.2f} M ha, {:.2f} t/ha".format(
        dec["prod1"] / 1e6, dec["area1"] / 1e6, dec["yld1"] / 1000))
    print("production {:+.1f} log points = area {:+.1f} + yield {:+.1f}; area share {:.0f}%".format(
        dec["d_prod"], dec["d_area"], dec["d_yld"], 100 * dec["share_area"]))
    print("Egypt yield / world yield 2024: {:.2f}x; vs Northern Africa: {:.2f}x".format(
        egypt.yield_kg_ha.loc[2024] / world.yield_kg_ha.loc[2024],
        egypt.yield_kg_ha.loc[2024] / north.yield_kg_ha.loc[2024]))


if __name__ == "__main__":
    sys.exit(main())
