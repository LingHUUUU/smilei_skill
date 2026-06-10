# input.py 踩坑笔记

## number_of_cells vs cell_length

**规则**：用 `number_of_cells`，不用 `cell_length`
**为什么**：`cell_length` 经浮点除法可能导致 `Lx/dx = 1280.003`，ceil 后变 1281，patch 对齐后格点数偏离预期
**错误写法**：
```python
Main(grid_length=[Lx], cell_length=[dx], ...)
```
**正确写法**：
```python
Main(grid_length=[Lx], number_of_cells=[Nx], number_of_patches=[npx], ...)
```

---

## number_of_patches 必须是 2 的幂

**规则**：`number_of_patches` 每个方向必须是 2 的幂（1, 2, 4, 8, 16...）
**为什么**：Smilei 内部用二叉树做负载均衡，非 2 的幂会报错或性能下降
**约束**：`Nx % npx == 0` 且 `Ny % npy == 0`

---

## 1D 没有 PML

**规则**：1D 模拟不能用 PML 边界条件
**为什么**：Smilei 源码只有 `ElectroMagnBC2D_PML`、`ElectroMagnBC3D_PML`、`ElectroMagnBCAM_PML`，没有 1D 实现
**报错**：`Unknown EM x-boundary condition PML`
**错误写法**：
```python
EM_boundary_conditions = [["PML", "PML"]]
```
**正确写法**：
```python
EM_boundary_conditions = [["silver-muller", "silver-muller"]]
```

---

## 时间曲线必须在 Main() 之后

**规则**：`tgaussian()`、`ttrapezoidal()`、`tsin2()` 等时间曲线函数必须在 `Main()` 块之后调用
**为什么**：这些函数内部读取 `Main.simulation_time` 等参数，Main() 之前调用会报错
**报错**：`XXX profile has been defined before Main()`
**正确顺序**：物理常数 → 网格参数 → `Main(...)` → 时间曲线 → `Laser(...)` / `Species(...)`

---

## regular 分布的 ppc 约束

**规则**：`position_initialization = "regular"` 时，`particles_per_cell` 必须为维度幂次
**为什么**：regular 分布在每维均匀放置粒子，非幂次无法均分
**约束**：1D 用 n¹（1, 2, 4, 8），2D 用 n²（4, 16, 36），3D 用 n³（8, 27, 64）
**报错**：`createPosition error`（如 2D 下 ppc=20）
**非幂次解法**：
```python
Species(
    position_initialization = "regular",
    regular_number = [4, 5],   # 4 in x, 5 in y → total = 20 in 2D
    ...
)
```

---

## reference_angular_frequency_SI 必须设置

**规则**：`Main()` 中必须设置 `reference_angular_frequency_SI = omega0`
**为什么**：碰撞、电离、QED 等模块依赖此参数做单位换算，缺失会导致物理结果错误（不报错）

---

## 默认温度 100 eV

**规则**：用户不指定温度时，默认设 100 eV
**为什么**：过低温度会放大数值噪声，过高温度会掩盖物理过程
```python
eV = 1.0 / 511000.0       # 1 eV 的归一化值
temperature = [100.0 * eV]  # 默认 100 eV
```

---

## 默认输出频率：每 10 个光周期

**规则**：用户不指定频率时，默认每 10 个光周期输出一次
**为什么**：平衡时间分辨率和数据量。对 lambda=1µm、dt≈0.317fs 的典型模拟，约每 200 步输出
```python
T0 = 2.0 * math.pi  # 一个光周期（Smilei 单位）
every = max(1, int(10 * T0 / dt))
```

---

## Smilei 没有预定义便利变量

**规则**：所有单位转换必须从第一性原理定义
**为什么**：不像 EPOCH 有 `micron`、`femto` 等内置变量，Smilei 需要手动定义 `um`、`fs` 等转换因子

---

## 测试模式

**规则**：`./smilei_test input.py` 只初始化不运行，检查 namelist 一致性
**约束**：必须在 1 个 MPI 进程下运行
**可选**：`./smilei_test 1024 12 namelist.py` 指定 MPI/OpenMP 配置
