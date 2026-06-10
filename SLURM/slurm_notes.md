# Slurm 踩坑笔记

## 日志目录必须先创建

**规则**：`sbatch` 提交前必须 `mkdir -p submit/logs/`
**为什么**：Slurm 在提交时解析 `--output/--error` 路径，目录不存在则日志静默丢失，作业 FAILED 无任何诊断信息
**错误流程**：直接 `sbatch submit_array.job` → 日志丢失，无法排查
**正确流程**：
```bash
mkdir -p submit/logs/
sbatch submit_array.job
```

---

## 用 mpirun 不用 srun

**规则**：使用 `mpirun -np $SLURM_NTASKS`，不是 `srun`
**为什么**：Smilei 对 srun 的支持不完善，可能导致进程绑定问题

---

## OpenMPI vader 不稳定

**规则**：OpenMPI 2.x 不稳定时加 `--mca btl ^vader`
**为什么**：vader 协议在某些节点上会导致通信错误
```bash
mpirun --mca btl ^vader -np $SLURM_NTASKS smilei input.py
```

---

## number_of_patches 必须能被 MPI 进程数整除

**规则**：`number_of_patches` 的乘积必须能被 `$SLURM_NTASKS` 整除
**为什么**：否则 Smilei 无法均匀分配 patch 到进程，报错或性能下降
**示例**：`npx=8, npy=8` → 64 个 patch，可用 2, 4, 8, 16, 32, 64 个 MPI 进程

---

## 资源配比

**规则**：`ntasks-per-node × cpus-per-task ≤ 每节点核心数 (56)`
**为什么**：超配会导致线程竞争，性能反而下降
**标准配置**：`ntasks-per-node=2`，`cpus-per-task=28`，充分利用 56 核

---

## 长任务时间要给足

**规则**：`--time` 给足余量，避免作业被提前 kill
**为什么**：Slurm 到时间强制终止，已完成的计算全部丢失
**格式**：`--time=7-24:00:00` 表示 7 天 24 小时

---

## 日志命名

**规则**：`%A` = 主 job ID，`%a` = array task ID
**为什么**：便于区分不同任务的输出，快速定位失败的 case
```bash
#SBATCH --output=submit/logs/array_%A_%a.out
#SBATCH --error=submit/logs/array_%A_%a.err
```
