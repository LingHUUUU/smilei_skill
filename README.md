# Smilei Skill for Claude Code

A Claude Code skill that makes working with [Smilei](https://smileipic.github.io/) PIC (Particle-In-Cell) simulations a breeze! Whether you're setting up a laser-plasma simulation from scratch, debugging a stubborn namelist, or generating publication-quality plots, this skill has your back.

## What Can It Do?

**Project Management**
- Create new simulation projects with the right directory structure
- Add new cases (工况) to existing projects
- Set up project templates with proper naming conventions

**Simulation Input**
- Write and modify `input.py` namelist files for 1D/2D/3D simulations
- Configure species, lasers, diagnostics, boundary conditions, and more
- Catch common pitfalls before they waste your compute hours

**Post-Processing**
- Read diagnostic data with `happi`
- Generate field plots, phase space plots, and animated GIFs
- Write custom post-processing scripts

**HPC & Slurm**
- Generate Slurm submission scripts
- Configure MPI runs on cluster partitions
- Troubleshoot common cluster issues

**Troubleshooting**
- Self-heating, boundary reflections, load imbalance, NaN issues — you name it
- Quick diagnostics to isolate problems fast

## Installation

Copy or symlink this directory into your Claude Code skills folder:

```bash
# Option 1: Copy
cp -r smilei ~/.claude/skills/

# Option 2: Symlink (recommended for development)
ln -s /path/to/smilei ~/.claude/skills/smilei
```

## How to Use

Just talk to Claude Code naturally! Here are some examples:

```
"帮我创建一个新的 Smilei 项目，研究双色光快点火"
"写一个 2D 的 input.py，模拟激光打靶"
"帮我画一下 Ex 场的演化 gif"
"这个模拟跑不起来，帮我看看什么问题"
"添加一个新的 case，激光强度改成 1e20"
```

The skill will automatically route your request to the right knowledge base — whether that's input file templates, post-processing recipes, or Slurm configuration.

## Skill Structure

```
smilei/
├── SKILL.md                  ← Main entry point & task routing
├── README.md                 ← You're reading this!
├── SOURCES/                  ← Smilei official docs (API reference)
│   ├── sources_index.md      ← Topic index
│   ├── Use/namelist/         ← Namelist parameter reference
│   ├── Use/happi/            ← Happi post-processing API
│   └── Understand/           ← Units, algorithms, physics modules
├── TEMPLATES/                ← Ready-to-use code templates
│   ├── INPUT/                ← 1D/2D/3D namelist templates
│   ├── POSTPROCESSING/       ← Plotting & data reading scripts
│   ├── submit_template.sh    ← Slurm submission template
│   └── project_structure.md  ← Directory layout guide
├── PROJECTS/                 ← Project creation & management
├── INPUT/                    ← Namelist writing guidance & pitfalls
├── POSTPROCESSING/           ← Post-processing guidance & pitfalls
└── SLURM/                    ← Cluster job submission guidance
```

## Design Philosophy

The skill is organized in layers:

| Layer | Purpose | Think of it as... |
|-------|---------|-------------------|
| **Guide** (`*.md` routes) | Task routing — tells Claude what to read | Table of contents |
| **Notes** (`*_notes.md`) | Hard-won lessons, pitfalls, "don't do this" | Field notes from the trenches |
| **Templates** | Complete, copy-ready code | Recipes |
| **Sources** | Official API details | Reference dictionary |

This layered approach means Claude starts with the minimum context needed, and only digs deeper when your question requires it. Fast for simple tasks, thorough for complex ones.

## HPC Environment

The default configuration assumes:
- Slurm cluster with `cu` partition
- 2x28 CPUs per node
- MPI via `mpirun -np $SLURM_NTASKS smilei input.py`
- Conda environment: `conda activate pic`

You can customize these in `SKILL.md` to match your cluster setup.

## Customization

Want to adapt this skill for your own workflow?

1. **Edit `SKILL.md`** — Update the HPC environment section to match your cluster
2. **Add your own notes** — Drop lessons learned into the `*_notes.md` files
3. **Extend templates** — Add templates for your common simulation types
4. **Update SOURCES** — Add Smilei documentation pages you frequently reference

## Contributing

Found a bug? Have a useful tip to add? PRs welcome!

1. Fork this repo
2. Make your changes
3. Submit a pull request

## Acknowledgments

Built for use with [Smilei](https://smileipic.github.io/), an open-source Particle-In-Cell code for laser-plasma interaction simulations.

---

*Happy simulating! If this skill saves you time, consider giving it a star.*
