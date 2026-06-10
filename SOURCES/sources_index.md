# SOURCES 索引

Smilei 官方文档，按主题分类。当 guide 中的模板和 conventions 无法覆盖需求时，根据以下索引选择性阅读。

## Namelist 参数参考

| 主题 | 文件 |
|------|------|
| 总索引 | [Use/namelist/_index.md](Use/namelist/_index.md) |
| 通用规则 | [Use/namelist/00_general.md](Use/namelist/00_general.md) |
| Main 变量（几何、网格、时间步、BC、PML） | [Use/namelist/01_main.md](Use/namelist/01_main.md) |
| 负载均衡 | [Use/namelist/02_load_balancing.md](Use/namelist/02_load_balancing.md) |
| 移动窗口 | [Use/namelist/03_moving_window.md](Use/namelist/03_moving_window.md) |
| 电流/场滤波 | [Use/namelist/04_filtering.md](Use/namelist/04_filtering.md) |
| Species（位置、动量、电离、辐射） | [Use/namelist/05_species.md](Use/namelist/05_species.md) |
| 粒子注入与合并 | [Use/namelist/06_injector_merging.md](Use/namelist/06_injector_merging.md) |
| 激光 | [Use/namelist/07_lasers.md](Use/namelist/07_lasers.md) |
| 包络模型 | [Use/namelist/08_envelope.md](Use/namelist/08_envelope.md) |
| 外部场、天线、壁 | [Use/namelist/09_external_fields.md](Use/namelist/09_external_fields.md) |
| 碰撞与反应 | [Use/namelist/10_collisions.md](Use/namelist/10_collisions.md) |
| 辐射反应、QED | [Use/namelist/11_radiation_qed.md](Use/namelist/11_radiation_qed.md) |
| Scalar 诊断 | [Use/namelist/12a_scalar.md](Use/namelist/12a_scalar.md) |
| Fields 诊断 | [Use/namelist/12b_fields.md](Use/namelist/12b_fields.md) |
| Probe 诊断 | [Use/namelist/12c_probe.md](Use/namelist/12c_probe.md) |
| ParticleBinning 诊断 | [Use/namelist/12d_particle_binning.md](Use/namelist/12d_particle_binning.md) |
| Screen / RadiationSpectrum 诊断 | [Use/namelist/12e_screen_radiation.md](Use/namelist/12e_screen_radiation.md) |
| TrackParticles / Performances 诊断 | [Use/namelist/12f_track_perf.md](Use/namelist/12f_track_perf.md) |
| 时间选择、检查点、变量 | [Use/namelist/13_time_checkpoint.md](Use/namelist/13_time_checkpoint.md) |

## Happi 后处理 API

| 主题 | 文件 |
|------|------|
| 总索引 | [Use/happi/_index.md](Use/happi/_index.md) |
| happi.Open()、namelist 访问 | [Use/happi/00_open.md](Use/happi/00_open.md) |
| 共享参数（timesteps、units、subset） | [Use/happi/01_shared_parameters.md](Use/happi/01_shared_parameters.md) |
| 诊断构造器 | [Use/happi/02_diagnostics.md](Use/happi/02_diagnostics.md) |
| 数据方法（getData、getAxis） | [Use/happi/03_data_methods.md](Use/happi/03_data_methods.md) |
| 绘图（plot、animate、slide） | [Use/happi/04_plotting.md](Use/happi/04_plotting.md) |

## 其他参考

| 主题 | 文件 |
|------|------|
| 安装 | [Use/installation.md](Use/installation.md) |
| 运行模拟 | [Use/run.md](Use/run.md) |
| 密度分布 | [Use/profiles.md](Use/profiles.md) |
| 粒子初始化（从文件） | [Use/particle_initialization.md](Use/particle_initialization.md) |
| TrackParticles ID | [Use/ids.md](Use/ids.md) |
| 激光偏移 | [Use/laser_offset.md](Use/laser_offset.md) |
| 故障排除 | [Use/troubleshoot.md](Use/troubleshoot.md) |
| 单位与归一化 | [Understand/units.md](Understand/units.md) |
| 算法 | [Understand/algorithms.md](Understand/algorithms.md) |
| 物理模块 | [Understand/physics_modules.md](Understand/physics_modules.md) |
| 性能与并行 | [Understand/performances.md](Understand/performances.md) |
| 教程：基础 | [tutorials/basics.md](tutorials/basics.md) |
| 教程：高级 | [tutorials/advanced.md](tutorials/advanced.md) |
| 教程：并行计算 | [tutorials/perfs_parallel_computing.md](tutorials/perfs_parallel_computing.md) |
