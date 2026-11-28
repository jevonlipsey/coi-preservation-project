#!/bin/bash
#SBATCH --job-name=coi_experiments
#SBATCH --output=coi_run_%j.log      # stdout + stderr (%j = job ID)
#SBATCH --nodes=1                    # everything on one node
#SBATCH --ntasks=1                   # one task...
#SBATCH --cpus-per-task=100          # ...with 100 CPUs; run_experiments.py starts one worker per CPU
#SBATCH --mem=32G
#SBATCH --time=24:00:00

# Run from the repo root: sbatch scripts/run_jobs.slurm
source venv/bin/activate
python scripts/run_experiments.py
