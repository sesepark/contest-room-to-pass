# Room to Pass: code and results

Code and results for the paper *Room to Pass: How much of Seoul's sidewalk network can a delivery robot share with a wheelchair user?*

The paper applies Korea's outdoor-robot width limit (800 mm, or 1,200 mm where the sidewalk is at least 2,500 mm wide) to the recorded width of each segment in Seoul's sidewalk inventory. It classes each segment as *pass*, *wait* or *too narrow*.

## Data
Seoul Metropolitan Government, Sidewalk Statistics (서울시 보도 통계자료_2025.xlsx), Korea Open Government License Type 1:
https://data.seoul.go.kr/dataList/OA-22240/F/1/datasetView.do

## Reproduce
Python 3 standard library only. Fixed random seed 20261227.

```
sh run.sh "서울시 보도 통계자료_2025.xlsx"
```

| File | Contents |
|---|---|
| `code/load_xlsx.py` | reads the width and length columns from the XLSX |
| `code/model.py` | cleaning, classes, full scenario grid, Monte Carlo (10,000 draws), bootstrap (2,000 resamples) |
| `code/figs.py` | Figures 1–7 (SVG) |
| `code/numbers.py` | numbers quoted in the paper |
| `results/results.json` | full grid: 9 robot widths × 3 wheelchair widths × 5 furniture deductions, plus all other results |
| `results/n.json` | the formatted numbers used in the text |
| `paper/` | Typst source of the paper |

The Monte Carlo range (85–98%) uses assumed distributions: furniture deduction uniform on 0–1.0 m, wheelchair path 0.915 or 1.2 m with equal chance. It is a range over scenarios, not a confidence interval.

## AI use
The analysis code and the paper text were written by an AI model (Claude Opus 5.5) and checked by other AI tools; see Appendix C of the paper. All figures are drawn by code from the data.
