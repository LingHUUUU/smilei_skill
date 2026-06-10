---
name: smilei
description: "Use this skill when working with Smilei PIC (Particle-In-Cell) simulations for laser-plasma interaction. Covers writing namelists/input files, running simulations with MPI on Slurm clusters, post-processing with happi, and troubleshooting. Trigger when user mentions Smilei, PIC simulation, laser-plasma, namelist, happi, post-processing, or references .py input files in simulation directories. Also trigger for: 创建项目, 新建模拟, 新建case, 新建工况, 添加case, add case, 项目模板, 后处理, init project, project template, new project workflow, 绘制gif, 绘制场图, postprocess."
---

# Smilei PIC Simulation Skill

## Skill Structure

```
smilei/
├── smilei.md                 ← 当前文件：结构索引 + 分流规则
├── SOURCES/                  ← Smilei 官方文档（API 参考）
│   └── sources_index.md      ← 主题索引，按需查阅
├── TEMPLATES/                ← 代码模板（完整可复制）
│   ├── project_structure.md
│   ├── readme_template.md
│   ├── submit_template.sh
│   ├── INPUT/
│   │   ├── 1d_template.py
│   │   ├── 2d_template.py
│   │   └── 3d_template.py
│   └── POSTPROCESSING/
│       ├── reading_diags.py
│       ├── plot_fields.py
│       └── plot_tracks.py
├── PROJECTS/
│   ├── project.md            ← 路由：读什么
│   └── project_notes.md      ← 踩坑笔记
├── INPUT/
│   ├── input.md              ← 路由：读什么
│   └── input_notes.md        ← 踩坑笔记
├── POSTPROCESSING/
│   ├── postprocessing.md     ← 路由：读什么
│   └── postprocessing_notes.md ← 踩坑笔记
└── SLURM/
    ├── slurm.md              ← 路由：读什么
    └── slurm_notes.md        ← 踩坑笔记
```

## 各层职责

| 层 | 职责 | 类比 |
|---|------|------|
| guide (project.md 等) | 路由：根据任务告诉 AI 读什么 | 目录 |
| notes (*_notes.md) | 踩坑经验：报错原因、约束、"不要这样做" | 避坑指南 |
| TEMPLATES | 完整代码模板，可直接复制修改 | 菜谱 |
| SOURCES | 官方 API 参数细节 | 字典 |

## Task Routing

| 用户意图 | 读取文件 |
|---------|----------|
| 创建新项目、新建 case、修改项目结构 | [PROJECTS/project.md](PROJECTS/project.md) |
| 编写或修改 input.py | [INPUT/input.md](INPUT/input.md) |
| 后处理、绘图、生成 GIF | [POSTPROCESSING/postprocessing.md](POSTPROCESSING/postprocessing.md) |
| 提交模拟任务、配置 Slurm | [SLURM/slurm.md](SLURM/slurm.md) |
| 需要官方参数细节 | 查 [SOURCES/sources_index.md](SOURCES/sources_index.md) |

## HPC Environment

- Slurm partition `cu`, 2×28 CPUs/node
- MPI: `mpirun -np $SLURM_NTASKS smilei input.py`
- Conda: `conda activate pic`

## Troubleshooting

| Problem | Check |
|---------|-------|
| Not starting | Test mode: `./smilei_test input.py` (1 MPI process only) |
| Self-heating | Increase `interpolation_order` (2→4), increase ppc, reduce CFL |
| Boundary reflections | `silver-muller` + `remove` + PML layers |
| Load imbalance | `LoadBalancing(every=...)` block |
| OpenMPI unstable | `mpirun --mca btl ^vader` |
| Wrong physics results | Check `reference_angular_frequency_SI`, CFL, units normalization |
| NaN in profiles | Check Python-defined functions for NaN values |
| Simulation stops | Check `print_every` to isolate iteration; try coarser resolution |
