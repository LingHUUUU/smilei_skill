# Slurm 任务提交

1. 阅读 [slurm_notes.md](slurm_notes.md) 中的踩坑经验（日志目录、MPI 配置、资源配比等）。
2. 阅读 [TEMPLATES/submit_template.sh](../TEMPLATES/submit_template.sh)，根据项目实际情况替换占位符（`{JOB_NAME}`、`{PROJECT_BASE}`、`{DIRS}` 等）。
3. 编辑 `submit_array.job` 中的 `DIRS` 数组，加入所有 case 路径。
4. 确认 `submit/logs/` 目录已创建：`mkdir -p submit/logs/`。
5. 提交：`cd submit && sbatch submit_array.job`。
