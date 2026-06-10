# Smilei Project Directory Structure

## 核心原则

- **case** 是最小单元，包含 `data/` 和 `postprocessing/`
- 多个 case 组成**分组**（如 `ion_acc/`）
- 分组可**嵌套**（如 `ion_acc/high_intensity/I1_100/`），按研究需要构建
- 每个层级都可放置 `readme.md` 用于介绍该层内容

## 标准布局

```
<project_name>/                      # YYYYMMDD_主题
├── readme.md                        # 项目总览
├── Claude.md                        # 项目物理参数规范
├── article/                         # 参考文献
├── submit/
│   ├── submit_jobs.sh               # Slurm array job
│   └── logs/
├── reminder/
│   ├── logs.md
│   └── reminder.md
│
├── <group>/                         # 顶层分组（可多个）
│   ├── readme.md                    # 分组说明
│   ├── comparison/                  # 分组级对比脚本
│   │   ├── compare_*.py
│   │   └── result/
│   ├── <subgroup>/                  # 子分组（可嵌套）
│   │   ├── readme.md                # 子分组说明
│   │   └── <case>/                  # 工况目录
│   │       ├── readme.md            # case 参数与目标说明
│   │       ├── data/
│   │       │   └── input.py
│   │       ├── post/
│   │       │   └── post.ipynb
│   │       ├── postprocessing/
│   │       │   ├── task*.py
│   │       │   ├── result/
│   │       │   └── tmp/
│   │       └── postprocessing.md
│   └── <case>/                      # 直接 case
│       ├── readme.md
│       └── ...
```

## 目录用途

| 目录 | 用途 |
|------|------|
| `readme.md` | 该层级的介绍、参数说明、目标描述 |
| `data/` | input.py + 模拟输出（.h5 等） |
| `post/` | Jupyter notebook 分析 |
| `postprocessing/` | 后处理 Python 脚本 |
| `postprocessing/result/` | 后处理输出图片 |
| `comparison/` | 跨 case 对比脚本 |
| `submit/` | Slurm 提交脚本 |
| `reminder/` | 运行日志、提醒事项 |
| `article/` | 参考文献 |

## 命名规范

- 项目目录：`YYYYMMDD_主题`（如 `20260527_双色光快点火`）
- 分组目录：描述性名称（如 `ion_acc`, `original_parameter`）
- 工况目录：参数缩写（如 `I1_100`, `I1_30_I2_65`）
- 使用下划线 `_` 分隔，避免空格
