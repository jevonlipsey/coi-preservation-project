#!/bin/zsh
# Run after run_src_experiments.py finishes (or after wave 1 for TCP-only figures).
# Replays the new pressure chains, re-scores them on the 5 source-based collections, rebuilds every src figure.
set -e
cd "$(dirname $0)/../.."
export MAPS=src_resident,src_public_services,src_equity,src_economic,src_composite
# usage: finish_src.sh [tcp] [cs]   (only pass objectives whose chains are finished)
for obj in ${@:-tcp cs}; do
  OBJ=$obj CHAINMAP='src_*' NPROC=${NPROC:-6} python analysis/review/replay.py analysis/review/data/replay_src cog 55 100
done
SET=src python analysis/review/make_figures.py concentration cherry weights selection_elections enacted_pct headline elections enacted metric_lever three_levers feasible
python analysis/review/build_clean.py   # analysis-ready dataset (see analysis/review/DATA.md)
echo "finish_src done"
