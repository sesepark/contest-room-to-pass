#!/bin/sh
# Rebuild every number and figure from the Seoul sidewalk statistics file.
# usage: sh run.sh <서울시 보도 통계자료_2025.xlsx>
set -e
cd "$(dirname "$0")"
python3 -I code/load_xlsx.py "$1" results/segments.json
python3 -I code/model.py results/segments.json results/results.json
python3 -I code/figs.py results/results.json fig
(cd results && python3 ../code/numbers.py results.json n.json)
# optional: typst compile --root . --input n=../results/n.json --input fig=../fig paper/main.typ paper.pdf
