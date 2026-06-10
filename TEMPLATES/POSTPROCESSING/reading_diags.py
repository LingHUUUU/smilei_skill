import os
import math
import numpy as np
import matplotlib.pyplot as plt
import happi

# 确保输出目录存在 (遵循项目规范)
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.getcwd()  # 兼容 Jupyter 等交互式环境

DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "../data"))
POST_DIR = os.path.join(BASE_DIR, "post")
TMP_DIR = os.path.join(POST_DIR, "tmp", "gif_Ex")

# 确保输出目录和临时目录存在
os.makedirs(POST_DIR, exist_ok=True)
if os.path.exists(TMP_DIR):
    shutil.rmtree(TMP_DIR)  # 如果存在旧的临时文件夹，先清空
os.makedirs(TMP_DIR, exist_ok=True)
output_dir = "./result"

# =============================================================================
# 1. 模拟数据加载与时间步精准解析 (推荐规范)
# =============================================================================
print("正在读取模拟元数据...")
# happi.Open 完整手册：
# happi.Open(
#     results_path='DATA_DIR',                 # 数据路径，支持通配符如 "path/to/results*"
#     reference_angular_frequency_SI=None,    # 覆盖 Namelist 中的 SI 参考频率，用于单位强制换算
#     show=True,                              # 若为 False，则绘图时不会在屏幕上弹出窗口
#     verbose=False,                          # 是否打印详尽的后处理扫描信息
#     scan=True,                              # 若为 False，初始化时不扫描 HDF5 文件(无法使用大部分功能)
#     pint=True                               # 是否尝试加载 Pint 包进行单位管理
# )
S = happi.Open("DATA_DIR", verbose=False)

# 推荐：不要直接读取庞大的 HDF5，而是通过 namelist 的物理参数反推目标时间步
target_time_fs = 150.0  # 设定的目标物理时间 (fs)

omega0 = S.namelist.Main.reference_angular_frequency_SI
Tr = 1.0 / omega0
fs_sim = 1e-15 / Tr
dt = S.namelist.Main.timestep

target_step_theory = target_time_fs * fs_sim / dt
# 对齐到具体的 Field 诊断输出间隔 (以第一个 Field 诊断为例)
diag_every = S.namelist.DiagFields[0].every
target_step = int(round(target_step_theory / diag_every) * diag_every)

print(f"目标物理时间 {target_time_fs} fs -> 对应提取迭代步数: {target_step}")

# =============================================================================
# 2. 全量诊断读取操作手册
# =============================================================================

# -----------------------------------------------------------------------------
# 2.1 标量诊断读取 (Scalar)
# -----------------------------------------------------------------------------
diag_scalar = S.Scalar("Ukin", timesteps=target_step)
# Scalar 完整手册：
# S.Scalar(
#     scalar=None,            # 标量名称或表达式，如 "Uelm", "Ukin+Uelm"
#     timesteps=None,         # 目标时间步。若不传，则提取所有步长。传单值提取最接近的步长
#     units=[""],             # 单位换算要求，如 ["fs", "J"]
#     data_log=False,         # 是否对输出数据取对数 (log10)
#     data_transform=None     # 传入自定义 Python 函数对数据进行数学变换
# )

if len(diag_scalar.getTimesteps()) > 0:
    data_scalar = diag_scalar.getData()[0]
    print(f"当前时间步的总动能 Ukin: {data_scalar}")

# -----------------------------------------------------------------------------
# 2.2 网格场诊断读取 (Field)
# -----------------------------------------------------------------------------
diag_field = S.Field(0, "Ex", timesteps=target_step, units=["um", "fs"])
# Field 完整手册：
# S.Field(
#     diagNumber=0,           # namelist 中定义的 Field 诊断索引 (从 0 开始)
#     field="Ex",             # 场分量名称，支持数学表达式如 "Jx+Jy", "Rho_electron"
#     timesteps=target_step,  # 目标时间步
#     subset=None,            # 局部切片，语法1：{"x": 10.0}。语法2：{"x": [10, 80]}。语法3：{"x": [10, 80, 4]} (注意 step=4 是以网格数为单位)
#     average=None,           # 降维平均，语法同 subset。如 {"y": "all"} 会沿 y 轴全量平均，将其降为 1D 数组
#     units=["um", "fs"],     # 单位规范列表。定义后 getData() 返回的就是换算后的物理值
#     data_log=False,         # 对数变换
#     data_transform=None,    # 自定义数据变换函数
#     moving=False,           # 若为 True，X 坐标轴的数据将根据移动窗口 (Moving Window) 进行偏移
#     export_dir=None         # 若传入路径，则提取的同时将其导出为 VTK 格式
#     # --- AMcylindrical 几何专有参数 ---
#     # theta=0.0,            # 提取穿过指定角度的 2D 极平面
#     # build3d=[[x0,x1,dx], [y0,y1,dy], [z0,z1,dz]], # 插值构建出 3D 笛卡尔网格场
#     # modes=None            # 指定仅提取部分角向模，如 [0, 1]
# )

if len(diag_field.getTimesteps()) > 0:
    # 注意：2D 情况下 getData() 返回的是 [T, X, Y] 结构的列表，取 [0] 得到该步长的 2D array
    # 绘制图像时，务必使用 .T 对数据进行转置，使坐标轴符合直觉 (X为横轴，Y为纵轴)
    data_Ex = diag_field.getData()[0].T 
    x_axis = diag_field.getAxis("x")
    y_axis = diag_field.getAxis("y")
    print(f"成功加载场数据 Ex，网格尺寸: {data_Ex.shape}")

# -----------------------------------------------------------------------------
# 2.3 探针诊断读取 (Probe)
# -----------------------------------------------------------------------------
diag_probe = S.Probe(0, "Ex", timesteps=target_step)
# Probe 完整手册：
# S.Probe(
#     probeNumber=0,          # namelist 中定义的 Probe 诊断索引
#     field="Ex",             # 分量名称，如 "Bx", "Rho"
#     subset=None,            # 探针切片，轴名称固定为 "axis1", "axis2", "axis3"
#     average=None,           # 探针均值，如 {"axis2": "all"}
#     ... (其余参数与 Field 相同)
# )
# 进阶方法：diag_probe.changeField("Ey") # 可以在不重新初始化对象的情况下快速切换读取另一个物理量

# -----------------------------------------------------------------------------
# 2.4 宏粒子相空间/直方图读取 (ParticleBinning)
# -----------------------------------------------------------------------------
diag_binning = S.ParticleBinning(0, timesteps=target_step)
# ParticleBinning 完整手册：
# S.ParticleBinning(
#     diagNumber=0,           # namelist 中定义的诊断索引。支持组合运算，如 "#0/#1" (诊断0除以诊断1)
#     timesteps=target_step,  # 目标时间步
#     subset=None,            # 局部切片，轴名称需使用 namelist 定义的轴，如 "x", "px", "ekin"
#     average=None,           # 降维平均，如 {"px": "all"}
#     ... (其余参数与 Field 相同)
# )
# 提取该诊断所设定的所有物理轴向刻度数据
# axis_1 = diag_binning.getAxis("x")
# axis_2 = diag_binning.getAxis("px")

# -----------------------------------------------------------------------------
# 2.5 屏幕诊断读取 (Screen)
# -----------------------------------------------------------------------------
diag_screen = S.Screen(0, timesteps=target_step)
# Screen 完整手册：
# 参数设定与 ParticleBinning 完全相同。它本质上是仅统计穿过界面的粒子的 Histogram。
# 提取的轴刻度可以通过 diag_screen.getAxis("a") 或 ("b") 获取投影面的坐标。

# -----------------------------------------------------------------------------
# 2.6 宏粒子追踪数据极速读取 (TrackParticles) - 核心重点
# -----------------------------------------------------------------------------
diag_track = S.TrackParticles("electron", 
                              axes=["x", "y", "px", "py", "w"], 
                              timesteps=target_step, 
                              sort=False)
# TrackParticles 完整手册：
# S.TrackParticles(
#     species="electron",     # 被追踪的宏粒子物种名称
#     axes=["px", "w"],       # 【极度推荐】显式传入所需轴，不传则全读。w代表权重。避免无用 I/O 撑爆内存
#     timesteps=target_step,  # 【极度推荐】精准时间步提取
#     sort=False,             # 【极度推荐】关闭粒子 ID 排序。极大提升读取速度，防止内存溢出。
#                             # 若设为 True 或传入条件 (如 "px>0")，则会在当前目录生成额外的 sorted_xxx.h5 排序文件
#     select="",              # 筛选指令。如 "any(t>0, px>1.)"。仅在 sort=True 时可用。
#     length=None,            # 每个追踪轨迹的长度（以迭代步数为单位），常用于绘图
#     units=["um", "fs"]      # 单位规范
# )

if len(diag_track.getTimesteps()) > 0:
    data_dict = diag_track.getData()
    # 【避坑指南】当 sort=False 极速模式开启时，返回的是嵌套字典，不能用 data[0] 读取
    actual_step = data_dict['times'][0]      # 获取实际存储的时间步键
    particle_data = data_dict[actual_step]   # 进入该时间步的数据字典
    
    # 获取底层的 numpy 数组
    px_array = particle_data['px']
    w_array = particle_data['w']
    print(f"极速加载 TrackParticles 成功！抽取到 {len(px_array)} 个宏粒子。")

# -----------------------------------------------------------------------------
# 2.7 性能与定时器读取 (Performances)
# -----------------------------------------------------------------------------
# diag_perf = S.Performances(raw="timer_particles")
# Performances 完整手册：
# S.Performances(
#     raw=None,               # 模式 1：获取每个 MPI 进程的具体参数，如 "timer_total", "memory_total", "timer_particles"
#     map=None,               # 模式 2：映射到空间坐标上的负载，如 "total_load"
#     histogram=None,         # 模式 3：列表形式 ["quantity", min, max, nsteps] 生成负载直方图
#     cumulative=True,        # True 则累积时间，False 则输出每步时间
#     species=None            # 与 raw="vecto" 结合使用，查看某个物种的局部矢量化开关状态
# )
