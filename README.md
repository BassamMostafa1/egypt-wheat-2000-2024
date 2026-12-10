# Egypt's wheat output, 2000-2024: more land, or better yields?

A small, reproducible analysis of FAOSTAT open data. One question, one dataset, two charts.

## The question

Egypt's wheat production rose from about 8.1 million tonnes (average of 2010-2012) to about 9.4 million tonnes (average of 2022-2024). Output can only rise two ways: more hectares harvested, or more grain per hectare. Which one did the work in Egypt, and how much room is left in each?

## The answer, in one line

Growth was split fairly evenly: about 44% of the increase came from more harvested area and 56% from higher yields, and the yield side is already high by any comparison - Egypt's 2024 yield was about 1.9 times the world average and 2.4 times the Northern Africa average.

## The data

- Source: **FAOSTAT**, domain **Crops and livestock products (QCL)**, bulk download
  `Production_Crops_Livestock_E_All_Data_(Normalized).zip`
  (<https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip>).
  File last modified 2025-12-31, downloaded 2026-12-10.
- Item: code **15**, "Wheat".
- Elements: **5312** Area harvested (ha), **5510** Production (t), **5412** Yield (kg/ha).
- Areas: **59** Egypt, **5000** World, **5103** Northern Africa (used only as comparison lines).
- Years used: 2000-2024.
- Licence: FAOSTAT data is published by FAO under CC BY 4.0. Attribute FAO when reusing.

Nothing in this repository is typed in by hand: `analysis.py` downloads the bulk file, filters those rows, and writes both the cleaned CSV and the charts.

## Method

1. Filter the bulk file down to wheat, the three elements above, and the three areas.
2. Compare two three-year averages - 2010-2012 and 2022-2024 - instead of single years, because a single Egyptian wheat year swings a lot with the harvest (2010, for example, was the lowest yield in the whole series at 5.57 t/ha, against 6.54 t/ha in 2011).
3. Decompose the change in log points. Because production = area x yield, the log change in production equals the log change in area plus the log change in yield, so the two parts add up exactly. The area share of growth is the area log change divided by the production log change.

## What the charts show

![Egypt: wheat production and harvested area, and yield against the world and the region](charts/fig1_egypt_wheat_trends.svg)

![Where Egypt's extra wheat came from: area versus yield](charts/fig2_growth_decomposition.svg)

`charts/fig1_egypt_wheat_trends.png` / `.svg`

- Left panel: production and harvested area, 2000-2024. Production roughly tracks area in the early 2000s, then separates: from 2010 onward output moves up and down while area stays inside a narrow band of about 1.23 to 1.46 million hectares.
- Right panel: yield in tonnes per hectare for Egypt, the world, and Northern Africa. Egypt sits far above both for the whole period, and the gap has not closed - the world and the region are catching up slowly, not converging.

`charts/fig2_growth_decomposition.png` / `.svg`

- Production +14.2 log points (= +15.2% in level terms).
- Of which harvested area +6.3 log points (about 44% of the total).
- Of which yield +8.0 log points (about 56%).

Key figures (3-year averages, FAOSTAT QCL):

| | 2010-2012 | 2022-2024 | change |
|---|---|---|---|
| Production | 8.13 Mt | 9.36 Mt | +15.2% |
| Area harvested | 1.30 M ha | 1.39 M ha | +6.5% |
| Yield | 6.23 t/ha | 6.75 t/ha | +8.3% |

Context figures: the harvested area ranged from 0.98 M ha (2001) to 1.46 M ha (2015). The highest single-year yield in the series is 6.86 t/ha (2017). In 2024 Egypt's yield of 6.78 t/ha was 1.86 times the world figure (3.64 t/ha) and 2.35 times the Northern Africa figure (2.88 t/ha).

## Files

```
analysis.py                               the whole analysis, one file
data/egypt_wheat_faostat_qcl.csv          cleaned series, Egypt 2000-2024, with FAOSTAT flags
charts/fig1_egypt_wheat_trends.svg        production and area; yield against the world and the region
charts/fig2_growth_decomposition.svg      the area-versus-yield split
requirements.txt
```

The charts are committed as SVG (vector, readable in the browser and in this README). Running the script also writes a 200 dpi PNG copy of each chart next to the SVG, for slides.

## How to run

```bash
pip install -r requirements.txt
python analysis.py
```

The first run downloads a ~34 MB zip and streams a ~545 MB CSV out of it; the filtered rows are small. If you already have the bulk file, point at it and skip the download:

```bash
python analysis.py --zip /path/to/Production_Crops_Livestock_E_All_Data_(Normalized).zip
```

## Limitations

- This is one crop, one country, national totals. It says nothing about where in Egypt the wheat is grown, who grows it, or what it cost.
- FAOSTAT yield is derived from production divided by harvested area, not measured independently. Errors in either input show up in the yield series.
- Data quality varies by year. In this extract, 2024 is the weakest year: area harvested is flagged `I` (imputed by FAO), production `X` (figure from an external organization), and yield `E` (estimated). Earlier years are official figures (`A`). The 2022-2024 average therefore leans on one estimated year, which is one reason the comparison uses three years rather than one.
- Production and area are also affected by the Nile water allocation and by cropping-intensity decisions that this dataset does not contain, so the decomposition describes what happened, not why.
- The dataset contains no trade, stocks, consumption or price data, so this analysis does not measure self-sufficiency or import dependence.
- FAOSTAT revises historical series. Re-running later can produce slightly different numbers than the ones recorded here.

## Citation and reuse

FAO statistical databases are licensed under CC BY 4.0. FAO's terms require attribution in this format, so cite the data as:

> FAO. 2025. FAOSTAT: Crops and livestock products (QCL). Accessed on 10 December 2026. <https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip> Licence: CC-BY-4.0.

FAO's terms also require that nothing here suggests FAO sponsored, approved or endorsed this work, and the data must not be used to imply endorsement of any company or product. This is an independent analysis of FAO's public data; FAO has not reviewed it. Code in this repository: MIT.
