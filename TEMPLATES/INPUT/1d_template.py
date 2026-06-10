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
# 2. 模拟空间与时间参数定义 (遵循 Patch 完全对齐规范)
# =============================================================================
Lx_um = 30.0                      
Lx = Lx_um * um
pre_defined_dx = 0.02 * um        
number_of_patches = [16]          

# 自动计算精确的 cells_per_patch 和 dx，严格满足 Nx % Px == 0 的要求
cells_per_patch = [int(Lx / pre_defined_dx / number_of_patches[0]) + 1]
dx = Lx / (number_of_patches[0] * cells_per_patch[0])
dt = 0.95 * dx                    

simulation_time = 150.0 * fs      
diag_every = int(round(10.0 * fs / dt))

# 激光包络函数：Generic Laser 模块规定接受参数为时间 t
def By_profile(t):
    delay = 2.5 * tau_fwhm        
    if t < 0: return 0.0
    return a0 * math.exp(-((t - delay)/tau_fwhm)**2) * math.sin(t)

def Bz_profile(t):
    return 0.0

# =============================================================================
# 3. Main 核心配置块 (全面属性配置手册)
# =============================================================================
Main(
    geometry = "1Dcartesian",
    # 可选参数: "1Dcartesian", "2Dcartesian", "3Dcartesian", "AMcylindrical" (带方位角傅里叶模式分解的柱坐标几何)
    
    interpolation_order = 4,      
    # 可选参数: 2 (默认, 3点模板, 全几何支持), 4 (5点模板, 精度极高, 但不支持矢量化2D几何), 1 (仅在AM几何中支持)
    
    interpolator = "momentum-conserving",
    # 可选参数: "momentum-conserving" (经典动量守恒方案), "wt" (与时间步长相关的场插值方案)
    
    grid_length  = [Lx],
    # 或者是 number_of_cells = [总网格数], 二选一。在 AMcylindrical 中，第二维代表圆柱半径 r
    
    cell_length  = [dx],
    # 对应于每个方向的单网格大小，单位为 Lr
    
    simulation_time = simulation_time,
    # 或者是 number_of_timesteps = [总迭代步数], 二选一。单位为 Tr
    
    timestep = dt,
    # 或者是 timestep_over_CFL = [相对CFL时间步长长度], 二选一。单位为 Tr
    
    number_of_patches = number_of_patches,
    # 每个方向的 Patch 数量。硬性要求: 必须是 2 的幂，且总 Patch 数必须 >= MPI 进程总数
    
    patch_arrangement = "hilbertian",
    # 可选参数: "hilbertian" (默认, 沿希尔伯特曲线划分), "linearized_XY", "linearized_XYZ", "linearized_YX", "linearized_ZYX" (禁用Fields诊断)
    
    gpu_computing = False,
    # 可选参数: False (默认), True (激活 GPU 异构加速。注意：GPU 模式下强烈建议 1 个 MPI 映射 1 个 GPU，此时 patches 数需设小，cells_per_patch 设大)
    
    maxwell_solver = 'Yee',
    # 可选参数: 'Yee' (通用), 'M4' (通用), 'Cowan'/'Grassi'/'Lehe'/'Bouchard' (仅限2D), 'Lehe'/'Bouchard' (仅限3D), 'Lehe'/'Terzani' (仅限AM)
    
    solve_poisson = True,
    # 可选参数: True (初始时应用泊松修正场), False
    # 可选附加控制参数(未启用): poisson_max_iteration = 50000, poisson_max_error = 1e-14
    # 可选附加控制参数(未启用): solve_relativistic_poisson = False (开启相对论泊松修正), relativistic_poisson_max_iteration = 50000, relativistic_poisson_max_error = 1e-22
    
    EM_boundary_conditions = [["silver-muller", "silver-muller"]],
    # 可选参数项: "periodic" (周期), "reflective" (全反射), "silver-muller" (开边界/激光注入), "PML" (完美匹配层), "ramp??" (柱坐标开边界)
    # 语法支持: [[全边界统一]], [[X方向bc], [Y方向bc]], [[Xmin, Xmax], [Ymin, Ymax]]
    # 可选附加控制参数(未启用): EM_boundary_conditions_k = [[1.,0.],[-1.,0.]] (定义吸收边界的波矢注入方向)
    # 可选附加控制参数(未启用): number_of_pml_cells = [[10,10]] (当包含 PML 边界时，显式指定 PML 的网格层数)
    
    reference_angular_frequency_SI = omega0,
    # 选填参数。若激活了 碰撞(Collisions)、电离(Ionization)、辐射损失(Radiation Reaction) 或 QED 效应，则必须显式设置为 SI 值的正实数
    
    custom_oversize = 2,
    # 可选参数: 默认由插值阶数自动决定(通常为2)。代表 patch 之间的鬼细胞(Ghost cells)数量
    
    random_seed = 42,
    print_every = 100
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
    # 可选参数: "off" (适合每网格粒子数<10), "on" (适合每网格粒子数>10,按网格对粒子排序), "adaptive" (仅3D下支持,动态局部配置算子)
    reconfigure_every = 20,
    # 动态矢量化算子重新配置的迭代步数间隔
    initial_mode = "off"
    # 当激活 adaptive 模式且当前 patch 内部无粒子时的初始默认状态
)

# MovingWindow(  # 移动窗口配置备忘 (如需开启请取消注释)
#     time_start = 0.0,            # 窗口启动物理时间
#     velocity_x = 1.0,            # 窗口沿 X_max 方向推进的平均速度 (c基准，必须在 0 到 1 之间)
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
    # 可选参数: [By函数, Bz函数]。若在 AMcylindrical 几何中，则需使用参数：space_time_profile_AM = [Br_mode0, Bt_mode0, ...]
)

# --- 备选高级激光配置参考 (操作手册备忘) ---
# 1D 平面波创建器:
# LaserPlanar1D( box_side="xmin", a0=1., omega=1., polarization_phi=0., ellipticity=0., time_envelope=tconstant() )
# 2D 高斯波创建器:
# LaserGaussian2D( box_side="xmin", a0=1., focus=[50., 40.], waist=3., incidence_angle=0., polarization_phi=0., ellipticity=0. )
# 2D/3D 激光包络模型 (Laser Envelope):
# LaserEnvelope( omega=1., envelope_solver='explicit', envelope_profile=my_prof, Envelope_boundary_conditions=[["reflective"]] )
# 注：envelope_solver 可选 'explicit' 或 'explicit_reduced_dispersion' (长距离传输推荐，数值色散极小但 CFL 限制更严)

# =============================================================================
# 6. 宏粒子组态块 (Species 块及物理模型配置手册)
# =============================================================================
Species(
    name = "electron",
    
    position_initialization = "regular",
    # 可选参数: "regular" (规则排布), "random" (随机散放-常用), "centered" (单元中心分布-不支持AM几何)
    # 特殊高级参数: 还可以填入另一个 Species 的名字(直接复制位置)；或者传入一个指定空间坐标的 numpy 数组/HDF5 文件路径
    
    regular_number = [],
    # 选填参数: 仅当 position_initialization="regular" 时生效。一维无需指定。
    # 约束规约: 如果不填此项，在 2D 中 particles_per_cell 必须是完全平方数(1,4,9,16...)，在 3D 中必须是完全立方数(1,8,27...)。
    # 如果希望使用非幂次总数，例如20个粒子，需要在此显式指定空间轴排布，如 2D 下设置为 regular_number = [4, 5]
    
    momentum_initialization = "maxwell-juettner",
    # 可选参数: "maxwell-juettner" (相对论麦克斯韦热分布), "rectangular" (矩阵均匀分布), "cold" (零温度静止分布), 或者自定义 numpy 数组/HDF5 文件
    
    particles_per_cell = 50,      
    # 每个网格单元格中撒放的宏粒子数目。支持常数浮点数，或者传入 Python 空间轮廓函数 (Profile)
    
    mass = 1.0,
    # 粒子质量，以电子静止质量 me 为归一化单位
    
    charge = -1.0,
    # 粒子电荷量，以基本电荷 e 为归一化单位。支持 Profile 函数定义
    
    number_density = n0,
    # 或者是 charge_density = [电荷密度分布], 二选一。归一化到参考密度 Nr
    
    temperature = [Te],
    # 初始温度列表，单位为 m_e*c^2。语法格式: [Tx] 或者是 3轴各向异性温度 [Tx, Ty, Tz]
    
    boundary_conditions = [["reflective", "reflective"]],
    # 可选参数项: "periodic" (周期), "reflective" (反弹), "remove" (越界直接销毁), "stop" (动量强制清零), "thermalize" (热化边界)
    # 可选附加控制参数(未启用): thermal_boundary_temperature = [温度] (仅对热化边界生效，目前仅对 X 轴有效)
    
    time_frozen = 0.0,
    # 粒子保持冻结状态的截止物理时间（单位为 Tr）。冻结状态下粒子不发生位移，不贡献电流密度，但依旧贡献电荷密度
    
    pusher = "boris",
    # 可选参数: "boris" (经典的相对论 Boris 推推器), "borisnr" (非相对论 Boris), "vay" (Vay 推推器), "higueracary" (Higuera-Cary 推进方案), 
    # "norm" (光子专用的直线推进), "ponderomotive_boris" (激光包络专用推进)
    
    keep_interpolated_fields = [],
    # 进阶参数备忘: 显式指示将部分网格场直接常驻存储于粒子结构体内存中，可选：["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Wx", "Wy", "Wz"]
    
    # --- 辐射反应与 QED 变体模型手册 ---
    radiation_model = "none",
    # 可选参数: "none", "Landau-Lifshitz" (LL高能近似), "corrected-Landau-Lifshitz" (带量子修正的 cll), 
    # "Niel" (基于随机理论的 Niel 模型), "Monte-Carlo" (mc, 蒙特卡洛随机辐射发射模型)
    # 可选附加控制参数(未启用): radiation_photon_species = "photon" (配合 mc 模型用于存储高能宏光子的新物种名)
    # 可选附加控制参数(未启用): radiation_photon_sampling = 1 (每次辐射事件产生的光子权重细分度)
    # 可选附加控制参数(未启用): radiation_max_emissions = 10 (单时间步光子发射缓冲上限，过大极度消耗内存)
    # 可选附加控制参数(未启用): radiation_photon_gamma_threshold = 2 (触发宏光子创建的能量阈值，默认2代表2倍电子静止能量)
    
    # --- 粒子合并机制 (Merging) ---
    merging_method = "none"
    # 可选参数: "none", "vranic_cartesian" (基于卡氏动量空间的 Vranic 方法), "vranic_spherical" (球形动量空间 Vranic 压缩)
    # 可选附加参数: merge_every = 5, merge_min_particles_per_cell = 16, merge_max_packet_size = 4, merge_momentum_cell_size = [16,16,16]
)

Species(
    name = "ion_He",
    position_initialization = "regular",
    momentum_initialization = "maxwell-juettner",
    particles_per_cell = 50,
    mass = 1836.0 * 4.0,
    charge = 1.0,
    number_density = n0,
    temperature = [Ti],
    boundary_conditions = [["reflective", "reflective"]],
    time_frozen = 0.0,
    
    # --- 场电离物理模型 (Ionization 手册) ---
    atomic_number = 2,                 
    # 元素的原子序数。若启用隧道电离或核反应，则此项必填且必须小于等于 101
    
    maximum_charge_state = 2,          
    # 允许该物种发生电离所能达到的最大电荷态阶数
    
    ionization_model = "tunnel",       
    # 可选参数: "none" (完全关闭电离), "tunnel" (经典隧道电离 PPT-ADK 理论), "tunnel_full_PPT" (考虑磁量子数), 
    # "tunnel_envelope_averaged" (针对激光包络模型的周期平均电离), "from_rate" (用户纯自定义速率电离)
    
    ionization_electrons = "electron", 
    # 指定电离剥离出来的次级轨道电子生成后，注入到哪一个现存的电子 Species 容器中
    
    bsi_model = "none"
    # 可选参数: "none", "Tong_Lin" (Tong-Lin 强场势垒抑制电离修正), "KAG" (Kostyukov-Artemenko-Golovanov 修正)
)

# =============================================================================
# 7. 全诊断配置块 (Diagnostics 运行期处理手册)
# =============================================================================

# 7.1 全局标量诊断
DiagScalar(
    every = diag_every,
    # 或者是具体的时间选择列表表达，如 [start, end, period, repeat, spacing]
    vars = ["Utot", "Ukin", "Uelm", "Ubal", "Ubal_norm", "Ukin_electron", "ExMax", "ExMin"]
    # 选填过滤参数。若完全隐藏(不传vars)，则默认保存全部可用标量。
    # 常见可选标量备忘: "Ukin", "Uelm", "Urad"(总辐射能), "UmBWpairs"(对产生能), "PoyXmin"(积累坡印廷流), "Ntot_electron"(宏粒子数)
)

# 7.2 网格场诊断
DiagFields(
    every = diag_every,
    # 可选附加控制参数(未启用): flush_every = 1 (强行将缓冲区写入 HDF5 磁盘文件的步长，高频写入会严重拖慢PIC模拟速度)
    time_average = 1,
    # 或者是大于1的整数。代表在指定的 every 输出前，连续对过去时间步的数据进行均值平滑处理
    fields = ["Ex", "Ey", "Ez", "Bx", "By", "Bz", "Jx", "Jy", "Jz", "Rho", "Rho_electron"],
    # 指定存储的网格物理量字段。在 AMcylindrical 几何下，x/y/z 需要全部更替为 l(纵向)、r(径向)、t(角向)
    # 激光包络特有字段备忘: "Env_A_abs" (包络绝对值), "Env_Chi" (等离子体极化率 susceptibility), "Env_E_abs" (包络电场强度)
    subgrid = None,
    # 进阶参数。支持切片过滤，例如只想存中间部分的网格：subgrid = numpy.s_[100:300::2]
    datatype = "double"
    # 可选参数: "double" (默认，8字节双精度浮点数), "float" (4字节单精度浮点数，能直接压缩一半的 Field HDF5 存储空间)
)

# 7.3 探针诊断
DiagProbe(
    every = diag_every,
    origin = [0.0],
    # 探针网格在多维空间下的绝对起点绝对坐标
    corners = [[Lx]],
    # 探针边界的绝对终点坐标（多维下为列表嵌套列表）。此外可换用相对向量定义：vectors = [[Lx, 0.]]
    number = [int(Lx / dx)],      
    # 在探针对应的各轴向上均匀布设的物理采样采样点数量（0-D 点探针无需传递此项）
    fields = ["Ex", "Ey", "Rho"],
    # 可选过滤字段项，默认不传时将自动保存全部电磁场、电荷密度与总电流密度
    time_integral = False
    # 可选参数: True (强制进行全时步时间积分。注意：此选项会强迫代码在每个时间步都做一次场插值计算，性能开销极大)
)

# 7.4 宏粒子 Binning 诊断 (相空间直方图生成器)
DiagParticleBinning(
    deposited_quantity = "weight",
    # 可选参数: "weight" (输出粒子数密度), "weight_charge" (电荷密度), "weight_charge_vx" (电流密度), 
    # "weight_ekin" (能量密度), "weight_p" (动量密度), 或者传入 lambda p: 自定义算子
    every = diag_every,
    time_average = 1,
    species = ["electron"],
    # 指定要进行统计的物种列表（可以包含多个物种联合统计）
    axes = [
        ["x", 0.0, Lx, int(Lx / dx)],
        # 一维轴组态语法: ["物理量类型", 最小值, 最大值, 划分区间数, "logscale"(可选对数轴), "edge_inclusive"(可选包含越界粒子)]
        # 物理量类型可选轴项: "x", "y", "z", "px", "py", "pz", "p", "vx", "vy", "vz", "v", "gamma", "ekin", "chi", "charge"
        ["px", -5.0, 5.0, 200]
    ]
)

# 7.5 屏幕诊断 (物理边界粒子透射计数器)
DiagScreen(
    shape = "plane",
    # 可选参数: "plane" (平面/直线表面), "sphere" (球形表面), "cylinder" (柱面)
    point = [Lx * 0.9],           
    # 直线面的绝对参考点物理位置
    vector = [1.0],               
    # 直线面的朝向法向量坐标
    direction = "forward",        
    # 可选参数: "both" (统计双向穿过), "forward" (仅统计顺着法线透射), "backward" (逆着法线), "canceling" (逆向穿过时计负数扣除)
    deposited_quantity = "weight",
    species = ["electron"],
    axes = [
        ["ekin", 0.001, 10.0, 150, "logscale", "edge_inclusive"]
    ],
    every = diag_every
)

# 7.6 粒子追踪诊断 (TrackParticles)
DiagTrackParticles(
    species = "electron",
    every = diag_every,
    # 可选附加控制参数(未启用): flush_every = 100 (高频大内存写入缓冲刷盘设置)
    # 可选附加控制参数(未启用): filter = my_filter_func (传入 Python 过滤函数，只有返回 True 的粒子才会被打上正整数 ID 激活追踪)
    attributes = ["x", "px", "py", "w"] 
    # 指定追踪记录的粒子属性字段列表。
    # 可选字段项: "x", "y", "z", "px", "py", "pz", "q" (瞬时电荷), "w" (权重), "chi" (量子 chi 参数), "Ex", "Ey", "Ez", "Bx", "By", "Bz" (粒子自带采样场)
)