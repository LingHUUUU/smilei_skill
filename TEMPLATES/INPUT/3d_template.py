import math
import numpy as np

# =============================================================================
# 1. 物理常数与单位转换定义 (Smilei 无量纲基准)
# =============================================================================
c = 299792458.0
me = 9.10938356e-31
e = 1.60217662e-19
eps0 = 8.8541878128e-12

# 激光基础参数与参考频率
lambda0 = 1.0e-6                  
omega0 = 2.0 * math.pi * c / lambda0

# Smilei 归一化参考量（无量纲化底座）
Tr = 1.0 / omega0                 # 参考时间: 1/omega_r
Lr = c / omega0                   # 参考长度: c/omega_r
Nr = eps0 * me * omega0**2 / (e**2) # 参考密度: 临界密度 nc (注意: 1/Nr 在量纲上是体积，但不等于 Lr^3)

# 常用单位转换到 Smilei 归一化单位
fs = 1.0e-15 / Tr
um = 1.0e-6 / Lr
eV = 1.0 / 511e3                  # 动能/温度归一化单位 (基准为 me*c^2 = 511 keV)

# =============================================================================
# 2. 模拟空间与时间参数定义 (3D 架构的 Patch 完全对齐规范)
# =============================================================================
Lx_um, Ly_um, Lz_um = 20.0, 10.0, 10.0
Lx, Ly, Lz = Lx_um * um, Ly_um * um, Lz_um * um

pre_defined_dx = 0.05 * um        
pre_defined_dy = 0.05 * um
pre_defined_dz = 0.05 * um

# 3D 下极其重要的约束：每个维度的 Patch 数量都必须是 2 的幂
# 强烈建议使 Px * Py * Pz >= MPI 进程总数
number_of_patches = [8, 4, 4]       

# 自动计算精确的 cells_per_patch 和 dx, dy, dz，严格满足 Nx % Px == 0 的要求
cells_per_patch = [
    int(Lx / pre_defined_dx / number_of_patches[0]) + 1,
    int(Ly / pre_defined_dy / number_of_patches[1]) + 1,
    int(Lz / pre_defined_dz / number_of_patches[2]) + 1
]
dx = Lx / (number_of_patches[0] * cells_per_patch[0])
dy = Ly / (number_of_patches[1] * cells_per_patch[1])
dz = Lz / (number_of_patches[2] * cells_per_patch[2])

# 3D 体系下的 CFL 稳定性条件计算
dt = 0.95 * (1.0 / math.sqrt(1.0/dx**2 + 1.0/dy**2 + 1.0/dz**2))                    

simulation_time = 150.0 * fs      
diag_every = int(round(10.0 * fs / dt))

# 激光包络函数：Generic Laser 模块在 3D 中规定接受参数为 (y, z, t)
a0 = 2.0                          
tau_fwhm = 25.0 * fs              
w0 = 3.0 * um  

def By_profile(y, z, t):
    delay = 2.5 * tau_fwhm        
    if t < 0: return 0.0
    # 增加双横向 (y, z) 高斯轮廓，光轴中心位于 (Ly/2, Lz/2)
    transverse_profile = math.exp(-((y - Ly/2.0)**2 + (z - Lz/2.0)**2) / w0**2)
    return a0 * transverse_profile * math.exp(-((t - delay)/tau_fwhm)**2) * math.sin(t)

def Bz_profile(y, z, t):
    return 0.0

# =============================================================================
# 3. Main 核心配置块 (全面属性配置手册)
# =============================================================================
Main(
    geometry = "3Dcartesian",
    # 可选参数: "1Dcartesian", "2Dcartesian", "3Dcartesian", "AMcylindrical" (带方位角傅里叶模式分解的柱坐标几何)
    
    interpolation_order = 2,      
    # 可选参数: 2 (默认, 3点模板, 推荐在3D中使用以降低内存和计算压力), 4 (5点模板, 精度极高, 但内存与通信开销巨大)
    
    interpolator = "momentum-conserving",
    # 可选参数: "momentum-conserving" (经典动量守恒方案), "wt" (与时间步长相关的场插值方案)
    
    grid_length  = [Lx, Ly, Lz],
    # 或者是 number_of_cells = [Nx, Ny, Nz], 二选一。
    
    cell_length  = [dx, dy, dz],
    # 对应于各方向的单网格大小，单位为 Lr
    
    simulation_time = simulation_time,
    # 或者是 number_of_timesteps = [总迭代步数], 二选一。单位为 Tr
    
    timestep = dt,
    # 或者是 timestep_over_CFL = [相对CFL时间步长长度], 二选一。单位为 Tr
    
    number_of_patches = number_of_patches,
    # 3D 必须为 [Px, Py, Pz]
    
    patch_arrangement = "hilbertian",
    # 可选参数: "hilbertian" (默认, 沿希尔伯特曲线划分), "linearized_XYZ", "linearized_ZYX" (禁用Fields诊断)
    
    gpu_computing = False,
    # 可选参数: False (默认), True (激活 GPU。注意：3D跑GPU时强烈建议 1 MPI = 1 GPU = 1 Patch，需大幅降低 patches 数，调大 cells_per_patch)
    
    maxwell_solver = 'Yee',
    # 可选参数 (3D限定): 'Yee' (通用), 'M4' (低色散通用), 'Lehe', 'Bouchard'
    
    solve_poisson = True,
    # 可选参数: True (初始时应用泊松修正场), False
    # 可选附加控制参数(未启用): poisson_max_iteration = 50000, poisson_max_error = 1e-14
    # 可选附加控制参数(未启用): solve_relativistic_poisson = False (开启相对论泊松修正), relativistic_poisson_max_iteration = 50000, relativistic_poisson_max_error = 1e-22
    
    EM_boundary_conditions = [
        ["silver-muller", "silver-muller"], # X 轴边界
        ["periodic", "periodic"],           # Y 轴边界
        ["periodic", "periodic"]            # Z 轴边界
    ],
    # 可选参数项: "periodic" (周期), "reflective" (全反射), "silver-muller" (开边界/激光注入), "PML" (完美匹配层)
    # 可选附加控制参数(未启用): EM_boundary_conditions_k = [[1.,0.,0.],[-1.,0.,0.],[0.,1.,0.],[0.,-1.,0.],[0.,0.,1.],[0.,0.,-1.]] (定义吸收波矢)
    # 可选附加控制参数(未启用): number_of_pml_cells = [[10,10], [10,10], [10,10]] (显式指定 3D 下各面 PML 的网格层数)
    # 可选附加控制参数(未启用): pml_sigma = [lambda x: 20*x**2], pml_kappa = [lambda x: 1+79*x**4]
    
    time_fields_frozen = 0.0,
    # 初始时刻电磁场冻结的时间
    
    reference_angular_frequency_SI = omega0,
    # 选填参数。若激活了 碰撞、电离、辐射损失 或 QED 效应，则必须显式设置为 SI 值的正实数
    
    custom_oversize = 2,
    # 可选参数: 默认由插值阶数自动决定。代表 patch 之间的鬼细胞(Ghost cells)数量
    
    use_BTIS3_interpolation = False,
    # 可选参数: 开启 B-TIS3 插值方案 (用于消除高频数值色散的算法)
    
    random_seed = 42,
    print_every = 100,
    print_expected_disk_usage = True
)

# =============================================================================
# 4. 域并行管理块 (LoadBalancing / Vectorization 进阶手册配置)
# =============================================================================
LoadBalancing(
    initial_balance = True,
    # 可选参数: True (初始化时即进行负载均衡调配), False (每个 MPI 均分等量 patches)
    every = 150,
    # 可选参数: 整数步数间隔。若设为 0，则在整个模拟生存期中完全关闭动态负载均衡机制
    cell_load = 1.0,
    # 空网格计算负载权重因子，归一化到单个宏粒子负载
    frozen_particle_load = 0.1
    # 单个冻结粒子的计算负载权重因子
)

Vectorization(
    mode = "adaptive",
    # 3D 强烈建议配置: "adaptive" (仅3D下支持。动态为每个 patch 选择最优的标量或矢量化推粒子算子，极大加速 3D 计算)
    # 备选参数: "off" (完全关闭), "on" (全局开启，按网格对粒子排序)
    reconfigure_every = 20,
    # 动态矢量化算子重新配置的迭代步数间隔
    initial_mode = "off"
    # 当激活 adaptive 模式且当前 patch 内部无粒子时的初始默认状态
)

# MovingWindow(  # 移动窗口配置备忘
#     time_start = 0.0,            # 窗口启动物理时间
#     velocity_x = 1.0,            # 窗口沿 X_max 方向推进的平均速度 (必须在 0 到 1 之间)
#     number_of_additional_shifts = 0, # 额外触发的瞬时位移 Patch 数量
#     additional_shifts_time = 0.0 # 触发额外瞬时位移的时刻
# )

# =============================================================================
# 5. 激光配置块 (Laser 变体配置手册)
# =============================================================================
Laser(
    box_side = "xmin",            
    # 可选参数: "xmin", "xmax", "ymin", "ymax", "zmin", "zmax"
    space_time_profile = [By_profile, Bz_profile]
)

# --- 备选高级激光配置参考 (操作手册备忘) ---
# 3D 高斯波创建器:
# LaserGaussian3D( box_side="xmin", a0=1., omega=1., focus=[Lx/2, Ly/2, Lz/2], waist=3., incidence_angle=[0.,0.], polarization_phi=0., ellipticity=0., time_envelope=tconstant() )
# 3D 激光包络模型 (Laser Envelope):
# LaserEnvelopeGaussian3D( a0=1., focus=[Lx/2, Ly/2, Lz/2], waist=3., time_envelope=tgaussian(), envelope_solver='explicit', Envelope_boundary_conditions=[["reflective"]] )
# 注：envelope_solver 可选 'explicit' 或 'explicit_reduced_dispersion'

# =============================================================================
# 6. 宏粒子组态块 (Species 块及物理模型配置手册)
# =============================================================================
Species(
    name = "electron",
    
    position_initialization = "regular",
    # 可选参数: "regular" (规则排布), "random" (随机散放), "centered" (单元中心分布)
    # 进阶: 可填入另一个 Species 名字进行复制，或传入 numpy 数组/HDF5 文件路径
    
    regular_number = [2, 2, 2],
    # 3D 核心内存优化点：若不填此项，particles_per_cell 必须是完全立方数 (1, 8, 27...)。
    # 填入 [2,2,2] 意为每网格在 x, y, z 均等距放 2 个，单网格合计 8 个，大幅节省 3D 内存且便于灵活分布。
    
    momentum_initialization = "maxwell-juettner",
    # 可选参数: "maxwell-juettner" (相对论麦克斯韦热分布), "rectangular" (矩形分布), "cold" (零温静止分布)
    
    particles_per_cell = 8,      
    # 每个网格单元格中撒放的宏粒子总数
    
    mass = 1.0,
    # 粒子质量，以 me 为单位
    
    charge = -1.0,
    # 粒子电荷量，以 e 为单位。支持 Profile 函数定义
    
    number_density = n0,
    # 或者是 charge_density。归一化到 Nr
    
    mean_velocity = [0.0, 0.0, 0.0],
    # [vx, vy, vz]，初始漂移速度，归一化到 c
    
    temperature = [Te],
    # 初始温度。语法格式: [T] 或 3轴各向异性温度 [Tx, Ty, Tz]
    
    boundary_conditions = [
        ["reflective", "reflective"], # X 轴边界
        ["periodic", "periodic"],     # Y 轴边界
        ["periodic", "periodic"]      # Z 轴边界
    ],
    # 可选参数项: "periodic", "reflective", "remove", "stop", "thermalize"
    # 可选附加控制参数(未启用): thermal_boundary_temperature = [温度]
    
    time_frozen = 0.0,
    # 冻结截止时间（单位 Tr）。冻结状态下粒子不动、无电流，但有电荷密度
    
    is_test = False,
    # 是否为不产生电荷与电流的纯测试粒子
    
    pusher = "boris",
    # 可选参数: "boris", "borisnr", "vay", "higueracary", "norm" (光子直线), "ponderomotive_boris" (包络专用)
    
    keep_interpolated_fields = [],
    # 选填: ["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Wx", "Wy", "Wz"] (强制将网格场常驻分配至粒子内存)
    
    # --- 辐射反应与 QED 模型手册 ---
    radiation_model = "none",
    # 可选参数: "none", "Landau-Lifshitz", "corrected-Landau-Lifshitz", "Niel", "Monte-Carlo"
    # 可选附加控制参数(未启用): radiation_photon_species = "photon" (宏光子目标池)
    # 可选附加控制参数(未启用): radiation_photon_sampling = 1 
    # 可选附加控制参数(未启用): radiation_max_emissions = 10 
    # 可选附加控制参数(未启用): radiation_photon_gamma_threshold = 2 
    
    # --- 粒子合并机制 (Merging) ---
    merging_method = "none"
    # 可选参数: "none", "vranic_cartesian", "vranic_spherical"
    # 可选附加参数: merge_every = 5, merge_min_particles_per_cell = 16, merge_max_packet_size = 4, merge_momentum_cell_size = [16,16,16]
)

Species(
    name = "ion_He",
    position_initialization = "regular",
    regular_number = [2, 2, 2],
    momentum_initialization = "maxwell-juettner",
    particles_per_cell = 8,
    mass = 1836.0 * 4.0,
    charge = 1.0,
    number_density = n0,
    temperature = [Ti],
    
    boundary_conditions = [
        ["reflective", "reflective"],
        ["periodic", "periodic"],
        ["periodic", "periodic"]
    ],
    time_frozen = 0.0,
    
    # --- 场电离物理模型 (Ionization 手册) ---
    atomic_number = 2,                 
    # 元素的原子序数。若启用隧道电离或核反应必填
    
    maximum_charge_state = 2,          
    # 允许的最大电荷态阶数
    
    ionization_model = "tunnel",       
    # 可选参数: "none" (关闭), "tunnel" (PPT-ADK), "tunnel_full_PPT" (含磁量子数), 
    # "tunnel_envelope_averaged" (包络平均), "from_rate" (自定义速率)
    
    ionization_electrons = "electron", 
    # 次级电子的目标存储 Species
    
    bsi_model = "none"
    # 可选参数: "none", "Tong_Lin", "KAG" (强场势垒抑制电离修正)
)

# =============================================================================
# 7. 全诊断配置块 (Diagnostics 运行期处理手册)
# =============================================================================

# 7.1 全局标量诊断
DiagScalar(
    every = diag_every,
    # 或者是具体时间选择列表表达 [start, end, period, repeat, spacing]
    vars = ["Utot", "Ukin", "Uelm", "Ubal", "Ubal_norm", "Ukin_electron", "ExMax", "ExMin"],
    # 常见可选标量备忘: "Ukin", "Uelm", "Urad", "UmBWpairs", "PoyXmin", "Ntot_electron"
    precision = 10
)

# 7.2 网格场诊断
DiagFields(
    every = diag_every,
    # 可选附加控制参数: flush_every = 1 (高频刷盘会严重拖慢3D模拟速度)
    time_average = 1,
    # 连续过去时间步的均值平滑处理
    fields = ["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Jx", "Jy", "Jz", "Rho", "Rho_electron"],
    # 激光包络特有字段备忘: "Env_A_abs", "Env_Chi", "Env_E_abs", "Env_Ex_abs"
    
    # 3D 强烈建议：使用 subgrid 进行切片截取（如仅截取 Z 轴中间那一层二维切面）以防止 HDF5 爆盘
    subgrid = np.s_[:, :, int(Lz/dz/2)], 
    
    # 3D 强烈建议：转为单精度浮点数，直接压缩一半磁盘空间
    datatype = "float"
    # 可选参数: "double" (8字节), "float" (4字节)
)

# 7.3 探针诊断
DiagProbe(
    every = diag_every,
    origin = [0.0, 0.0, 0.0],
    # 探针网格 3D 起点绝对坐标
    
    corners = [
        [Lx, 0.0, 0.0],
        [0.0, Ly, 0.0],
        [0.0, 0.0, Lz]
    ],
    # 3D 面探针的终点展开向量。分别框定 X, Y, Z 三个维度的延展体
    
    number = [int(Lx/dx/2), int(Ly/dy/2), int(Lz/dz/2)], 
    # 3D 体探针往往需要降采样（此处为原始分辨率的 1/2）
    
    fields = ["Ex", "Ey", "Rho"],
    time_integral = False,
    # 可选参数: True (极度耗时：强制在每一时步插值并时间积分)
    datatype = "float"
)

# 7.4 宏粒子 Binning 诊断 (相空间直方图生成器)
DiagParticleBinning(
    deposited_quantity = "weight",
    # 可选参数: "weight", "weight_charge", "weight_charge_vx", "weight_ekin", "weight_p", 或者传入 lambda p: ...
    every = diag_every,
    time_average = 1,
    species = ["electron"],
    axes = [
        # 语法: ["物理量类型", 最小值, 最大值, 划分区间数, "logscale", "edge_inclusive"]
        # 可选物理量: "x","y","z","px","py","pz","p","vx","vy","vz","v","gamma","ekin","chi","charge"
        ["x", 0.0, Lx, int(Lx / dx)],
        ["px", -5.0, 5.0, 200]
    ]
)

# 7.5 屏幕诊断 (物理边界粒子透射计数器)
DiagScreen(
    shape = "plane",
    # 可选参数: "plane" (面), "sphere" (球面), "cylinder" (柱面)
    point = [Lx * 0.9, Ly / 2.0, Lz / 2.0], 
    # 3D 屏幕的绝对参考点
    vector = [1.0, 0.0, 0.0], 
    # 屏幕的法向量
    direction = "forward",        
    # 可选参数: "both", "forward", "backward", "canceling" (逆向穿过扣除)
    deposited_quantity = "weight",
    species = ["electron"],
    axes = [
        ["a", -Ly/2.0, Ly/2.0, 50], # a 轴：投影面沿 Y 的横向扩展
        ["b", -Lz/2.0, Lz/2.0, 50], # b 轴：投影面沿 Z 的纵向扩展
        ["ekin", 0.001, 10.0, 100, "logscale", "edge_inclusive"]
    ],
    every = diag_every
)

# 7.6 粒子追踪诊断 (TrackParticles)
DiagTrackParticles(
    species = "electron",
    every = diag_every,
    # 可选附加控制参数(未启用): flush_every = 100 
    
    # 3D 追踪务必加入过滤函数！全量追踪极易撑爆内存。
    filter = lambda p: (p.x > Lx/2.0) * (p.px > 1.0), 
    
    attributes = ["x", "y", "z", "px", "py", "pz", "w"] 
    # 指定追踪字段。可选: "x","y","z","px","py","pz","q","w","chi","Ex","Ey","Ez","Bx","By","Bz"
)