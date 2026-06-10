#!/bin/bash
#SBATCH --job-name={JOB_NAME}
#SBATCH --partition=cu
#SBATCH --nodes={NODES}
#SBATCH --ntasks-per-node={NTASKS}
#SBATCH --cpus-per-task=28
#SBATCH --time={WALLTIME}
#SBATCH --array={ARRAY_RANGE}
#SBATCH --output=logs/array_%A_%a.out
#SBATCH --error=logs/array_%A_%a.err
#SBATCH --exclude={EXCLUDE_NODES}

BASE="{PROJECT_BASE}"

DIRS=(
    "${BASE}/{CASE1}/data"
    "${BASE}/{CASE2}/data"
    # 添加更多 case ...
)

TARGET_DIR=${DIRS[$SLURM_ARRAY_TASK_ID]}

if [ -d "$TARGET_DIR" ]; then
    echo "Simulation started at $(date)"
    echo "Array task ${SLURM_ARRAY_TASK_ID}: ${TARGET_DIR}"
    cd "$TARGET_DIR"
    mpirun -np $SLURM_NTASKS smilei input.py
    echo "Simulation finished at $(date)"
else
    echo "Directory $TARGET_DIR does not exist."
    exit 1
fi
