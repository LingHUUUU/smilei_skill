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
Tr = 1.0 / omega0                 
Lr = c / omega0                   
Nr = eps0 * me * omega0**2 / (e**2) 

# 常用单位转换到 Smilei 归一化单位
fs = 1.0e-15 / Tr
um = 1.0e-6 / Lr
eV = 1.0 / 511e3                  

# =============================================================================
# 2. 模拟空间与时间参数定义 (2D 架构的 Patch 完全对齐规范)
# =============================================================================
Lx_um = 30.0                      
Ly_um = 20.0
Lx = Lx_um * um
Ly = Ly_um * um

pre_defined_dx = 0.05 * um        
pre_defined_dy = 0.05 * um
number_of_patches = [16, 8]       

cells_per_patch = [
    int(Lx / pre_defined_dx / number_of_patches[0]) + 1,
    int(Ly / pre_defined_dy / number_of_patches[1]) + 1
]
dx = Lx / (number_of_patches[0] * cells_per_patch[0])
dy = Ly / (number_of_patches[1] * cells_per_patch[1])

dt = 0.95 * (1.0 / math.sqrt(1.0/dx**2 + 1.0/dy**2))                    

simulation_time = 150.0 * fs      
diag_every = int(round(10.0 * fs / dt))

a0 = 2.0                          
tau_fwhm = 25.0 * fs              
w0 = 5.0 * um                     

# 激光包络函数：Generic Laser 在 2D 中规定接受参数为 (y, t)
def By_profile(y, t):
    delay = 2.5 * tau_fwhm        
    if t < 0: return 0.0
    transverse_profile = math.exp(-((y - Ly/2.0) / w0)**2)
    return a0 * transverse_profile * math.exp(-((t - delay)/tau_fwhm)**2) * math.sin(t)

def Bz_profile(y, t):
    return 0.0

# =============================================================================
# 3. Main 核心配置块 (全面属性配置手册)
# =============================================================================
Main(
    geometry = "2Dcartesian",
    # 可选参数: "1Dcartesian", "2Dcartesian", "3Dcartesian", "AMcylindrical"
    
    interpolation_order = 4,      
    # 可选参数: 2 (默认, 3点模板), 4 (5点模板, 精度极高, 2D下开启时不支持矢量化), 1 (仅在AM几何支持)
    
    interpolator = "momentum-conserving",
    # 可选参数: "momentum-conserving" (动量守恒), "wt" (与时间步长相关的场插值方案)
    
    grid_length  = [Lx, Ly],
    # 或者是 number_of_cells = [Nx, Ny], 二选一。
    
    cell_length  = [dx, dy],
    # X 与 Y 方向的单网格大小，单位 Lr
    
    simulation_time = simulation_time,
    # 或者是 number_of_timesteps = [总迭代步数], 二选一。
    
    timestep = dt,
    # 或者是 timestep_over_CFL = [CFL乘子], 二选一。
    
    number_of_patches = number_of_patches,
    # [Px, Py]。硬性要求: 各维度必须是 2 的幂，且 Px*Py >= MPI 进程总数
    
    patch_arrangement = "hilbertian",
    # 可选参数: "hilbertian" (默认, 希尔伯特曲线), "linearized_XY", "linearized_YX"
    
    gpu_computing = False,
    # 可选参数: False, True (开启 GPU。GPU 模式建议一个 MPI 绑一个 GPU，增大 cells_per_patch)
    
    maxwell_solver = 'Yee',
    # 2D 可选参数: 'Yee', 'M4', 'Cowan', 'Grassi', 'Lehe', 'Bouchard'
    
    solve_poisson = True,
    # 可选参数: True (应用泊松修正场), False
    # poisson_max_iteration = 50000, 
    # poisson_max_error = 1e-14,
    # solve_relativistic_poisson = False,
    # relativistic_poisson_max_iteration = 50000,
    # relativistic_poisson_max_error = 1e-22,
    
    EM_boundary_conditions = [
        ["silver-muller", "silver-muller"], # X 轴边界 [Xmin, Xmax]
        ["periodic", "periodic"]            # Y 轴边界 [Ymin, Ymax]
    ],
    # 边界类型可选: "periodic", "reflective", "silver-muller", "PML"
    # EM_boundary_conditions_k = [[1.,0.],[-1.,0.],[0.,1.],[0.,-1.]],  # 选填：定义各吸收面的入射波矢 k 的方向
    # number_of_pml_cells = [[10,10], [10,10]],                        # 选填：定义 PML 吸收层厚度
    # pml_sigma = [lambda x : 20 * x**2],                              # 选填：PML sigma 衰减截面
    # pml_kappa = [lambda x : 1 + 79 * x**4],                          # 选填：PML kappa 分布截面
    
    time_fields_frozen = 0.0,
    # 初始时刻电磁场冻结的时间
    
    reference_angular_frequency_SI = omega0,
    # 若含碰撞、电离、辐射，则必须显式提供参考角频率。
    
    custom_oversize = 2,
    # 鬼细胞数量，默认随插值阶数变动，通常为 2。
    
    use_BTIS3_interpolation = False,
    # 开启 B-TIS3 插值方案 (消除高频数值色散的专用算法)
    
    print_every = 100,
    # 屏幕打印日志的频率
    
    print_expected_disk_usage = True,
    # 打印预计磁盘占用大小
    
    random_seed = 42
)

# =============================================================================
# 4. 域并行管理块
# =============================================================================
LoadBalancing(
    initial_balance = True,
    # 是否在第 0 步进行负载均衡
    every = 150,
    # 负载均衡重排间隔。设 0 则全程关闭。
    cell_load = 1.0,
    # 网格负载权重
    frozen_particle_load = 0.1
    # 冻结粒子的负载权重
)

Vectorization(
    mode = "off",
    # 2D 且 interpolation_order = 4 时，必须为 "off"！
    # 如果降级为 2 阶插值，可设为 "on" (按网格排序) 
    reconfigure_every = 20,
    initial_mode = "off"
)

# MovingWindow(  
#     time_start = 0.0,            
#     velocity_x = 1.0,            
#     number_of_additional_shifts = 0, 
#     additional_shifts_time = 0.0 
# )

# =============================================================================
# 5. 激光配置块 
# =============================================================================
Laser(
    box_side = "xmin",            
    space_time_profile = [By_profile, Bz_profile]
)

# =============================================================================
# 6. 宏粒子组态块 (Species 属性完全手册)
# =============================================================================
Species(
    name = "electron",
    
    position_initialization = "regular",
    # "regular" (规则), "random" (随机), "centered" (中心)
    # 或传入 numpy 数组 / HDF5 文件
    
    regular_number = [5, 5],
    # 2D中，若不填此项，particles_per_cell 必须是完全平方数。
    # 填此项代表在 X 方向放 5 个，Y 方向放 5 个，单网格合计 25 个。
    
    momentum_initialization = "maxwell-juettner",
    # "maxwell-juettner", "rectangular", "cold"
    
    particles_per_cell = 25,      
    
    mass = 1.0,
    # 以 me 为单位
    
    charge = -1.0,
    # 以 e 为单位。支持 Profile 函数定义。
    
    number_density = 0.05,
    # 或者是 charge_density。归一化到 Nr。
    
    mean_velocity = [0.0, 0.0, 0.0],
    # [vx, vy, vz]，初始漂移速度，归一化到 c。
    
    temperature = [10.0 * eV],
    # 或者是 [Tx, Ty, Tz]，各向异性温度，单位 m_e*c^2。
    
    boundary_conditions = [
        ["reflective", "reflective"], # Xmin, Xmax
        ["periodic", "periodic"]      # Ymin, Ymax
    ],
    # "periodic", "reflective", "remove", "stop", "thermalize"
    # thermal_boundary_temperature = [0.0], # 热化边界对应的温度
    # thermal_boundary_velocity = [0.0, 0.0, 0.0], 
    
    time_frozen = 0.0,
    # 冻结时间
    
    is_test = False,
    # 是否为不产生电流的测试粒子
    
    pusher = "boris",
    # "boris", "borisnr", "vay", "higueracary", "norm", "ponderomotive_boris"
    
    keep_interpolated_fields = [],
    # 选填: ["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Wx", "Wy", "Wz"]，强行常驻内存
    
    # --- 辐射与对撞机制 (选填) ---
    radiation_model = "none",
    # "none", "Landau-Lifshitz", "corrected-Landau-Lifshitz", "Niel", "Monte-Carlo"
    # radiation_photon_species = "photon", 
    # radiation_photon_sampling = 1,
    # radiation_max_emissions = 10,
    # radiation_photon_gamma_threshold = 2,
    
    # --- 粒子合并压缩机制 (选填) ---
    merging_method = "none"
    # "vranic_cartesian", "vranic_spherical"
    # merge_every = 5,
    # merge_min_particles_per_cell = 16,
    # merge_max_packet_size = 4,
    # merge_min_packet_size = 4,
    # merge_momentum_cell_size = [16,16,16]
)

Species(
    name = "ion_He",
    position_initialization = "regular",
    regular_number = [5, 5],
    momentum_initialization = "maxwell-juettner",
    mass = 1836.0 * 4.0,
    charge = 1.0,
    number_density = 0.05,
    temperature = [10.0 * eV],
    
    boundary_conditions = [
        ["reflective", "reflective"],
        ["periodic", "periodic"]
    ],
    
    # --- 电离模型 (选填) ---
    atomic_number = 2,                 
    # 隧道电离必填
    maximum_charge_state = 2,          
    # 允许的最高电离态
    ionization_model = "tunnel",       
    # "none", "tunnel", "tunnel_full_PPT", "tunnel_envelope_averaged", "from_rate"
    ionization_electrons = "electron", 
    # 剥离出的电子目标池
    bsi_model = "none"
    # "none", "Tong_Lin", "KAG" (势垒抑制修正)
)

# =============================================================================
# 7. 全诊断配置块 (Diagnostics 详尽手册)
# =============================================================================

# 7.1 全局标量诊断
DiagScalar(
    every = diag_every,
    # vars = ["Utot", "Ukin", "Uelm", "Ubal", "Ubal_norm", "Urad", "UmBWpairs"], # 限制输出变量
    precision = 10
    # 浮点数输出精度位数
)

# 7.2 网格场诊断
DiagFields(
    every = diag_every,
    # flush_every = 1,         # 缓冲刷盘频率（默认1，频繁刷盘严重降速）
    time_average = 1,          # 时间均值平滑步数
    fields = ["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Jx", "Jy", "Jz", "Rho", "Rho_electron"],
    # subgrid = None,          # 局部切片，例如: numpy.s_[100:300, 100:300]
    datatype = "double"        # "double" (8字节), "float" (4字节)
)

# 7.3 探针诊断
DiagProbe(
    every = diag_every,
    # flush_every = 1,
    origin = [0.0, 0.0],
    # 2D 起点坐标 [x, y]
    corners = [
        [Lx, 0.0],
        [0.0, Ly]
    ],
    # 2D 面探针的终点展开向量。也可替换为 vectors = [[Lx, 0.0], [0.0, Ly]]
    number = [int(Lx / dx), int(Ly / dy)],      
    # 面探针内部的网格节点数
    fields = ["Ex", "Ey", "Rho"],
    time_integral = False,
    # True 则每一小步都会强行在探针位置进行插值并时间积分 (极度耗时)
    datatype = "double"
)

# 7.4 宏粒子 Binning 诊断 (相空间与分布函数)
DiagParticleBinning(
    deposited_quantity = "weight",
    # "weight"(粒子数密度), "weight_charge"(电荷), "weight_charge_vx"(电流), "weight_ekin"(能流), "weight_p"(动量)
    every = diag_every,
    # flush_every = 1,
    time_average = 1,
    species = ["electron"],
    axes = [
        ["x", 0.0, Lx, int(Lx / dx)],
        ["y", 0.0, Ly, int(Ly / dy)]
        # 语法: ["物理量", min, max, 区间数, "logscale", "edge_inclusive"]
        # 可选物理量: "x","y","z","px","py","pz","p","vx","vy","vz","v","gamma","ekin","chi","charge"
    ]
)

# 7.5 屏幕诊断 (过面通量收集器)
DiagScreen(
    shape = "plane",
    # "plane" (面), "sphere" (球面), "cylinder" (柱面)
    point = [Lx * 0.9, Ly / 2.0], 
    # 定义面的参考点
    vector = [1.0, 0.0],          
    # 定义面的法向量方向
    direction = "forward",        
    # "both", "forward", "backward", "canceling" (逆向穿过算负)
    deposited_quantity = "weight",
    species = ["electron"],
    axes = [
        ["a", -Ly/2.0, Ly/2.0, 50],
        # a, b 轴指代该投影面上的横向/纵向扩展
        ["ekin", 0.001, 10.0, 100, "logscale", "edge_inclusive"]
    ],
    every = diag_every
    # flush_every = 1
)

# 7.6 粒子追踪诊断
DiagTrackParticles(
    species = "electron",
    every = diag_every,
    # flush_every = 100,       # 轨迹诊断强建议调大 flush_every
    # filter = lambda p: (p.px > 1.0), # python内联过滤函数，返回 True 才能被打上 ID
    attributes = ["x", "y", "px", "py", "w"] 
    # 记录列表："x","y","z","px","py","pz","q","w","chi","Ex","Ey","Ez","Bx","By","Bz"
)