#!/bin/zsh
# Run after run_src_experiments.py finishes (or after wave 1 for TCP-only figures).
# Replays the new pressure chains, re-scores them on the 5 source-based collections, rebuilds every src figure.
set -e
cd "$(dirname $0)/.."
export MAPS=src_resident,src_public_services,src_equity,src_economic,src_composite
# usage: finish_src.sh [tcp] [cs]   (only pass objectives whose chains are finished)
for obj in ${@:-tcp cs}; do
  OBJ=$obj CHAINMAP='src_*' NPROC=${NPROC:-6} python analysis/replay.py data/derived/replay_src cog 55 100
done
python analysis/metric_selection.py && SET=src python analysis/make_figures.py concentration cherry weights selection_elections enacted_pct headline elections enacted metric_lever choices feasible seat_odds metric_heatmap metric_basin pivotal competitiveness
python analysis/build_clean.py   # analysis-ready dataset (see docs/DATA.md)
echo "finish_src done"
