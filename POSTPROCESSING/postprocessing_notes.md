# 后处理踩坑笔记

## getData() 返回 list

**规则**：`getData()` 返回 `list`，必须取 `[0]`
**为什么**：直接当 array 用会触发 IndexError 或维度错误
**错误写法**：
```python
data = S.Field(0, 'Ex', timesteps=0).getData()
```
**正确写法**：
```python
data = S.Field(0, 'Ex', timesteps=0).getData()[0]
```

---

## timesteps 是复数

**规则**：参数名是 `timesteps`（复数），不是 `timestep`
**为什么**：`timestep` 是未知参数，不会报错但会被忽略
**错误写法**：
```python
S.Field(0, 'Ex', timestep=0)
```
**正确写法**：
```python
S.Field(0, 'Ex', timesteps=0)
```

---

## Field 参数顺序

**规则**：`S.Field()` 的 field 名必须是第二个位置参数或关键字参数
**为什么**：第一个字符串参数会被当作 diagNumber
**错误写法**：
```python
S.Field('Rho_electron', timestep=0)  # 'Rho_electron' 被当作 diagNumber
```
**正确写法**：
```python
S.Field(0, 'Rho_electron', timesteps=0)
```

---

## Rho_electron 是电荷密度

**规则**：`Rho_electron` 是 charge density (q×n)，不是 number density
**为什么**：电子电荷 q=-1，密度 30 nc 在数据中显示为 -30
**修正**：`getData()` 后取 `-data`，或 colormap 中设 `vmin` 为负

---

## getData() 返回 Smilei 归一化单位

**规则**：默认输出为 Smilei 归一化单位（Lr, Tr, nc 等）
**为什么**：直接使用会得到无量纲数，不是 µm、fs 等物理单位
**解法**：创建诊断对象时指定 `units` 参数，happi 自动换算
```python
F = S.Field(0, "Ex", units=["um", "fs"])
track = S.TrackParticles("electron", sort=False, units=["um", "fs"])
```
**注意**：`px`、`py` 等动量分量没有单位换算（始终是 m_e c）

---

## getTimesteps() 返回 ndarray

**规则**：`getTimesteps()` 返回 `numpy.ndarray`，用 `np.where()` 索引
**为什么**：ndarray 没有 `.index()` 方法
**错误写法**：
```python
idx = timesteps.index(target)
```
**正确写法**：
```python
idx = np.where(timesteps == target)[0][0]
```

---

## Field 数据轴

**规则**：Field 数据 `data[ix, iy]`，axis 0 = x，axis 1 = y
**为什么**：`imshow` 期望 (y, x) 布局，不转置会交换 x/y 轴
**正确写法**：
```python
ax.imshow(data.T, extent=[...], origin='lower')
```

---

## Screen 数据是累积的

**规则**：Screen 记录从模拟开始到当前时刻的累积数据，不需要手动累加
**为什么**：手动累加会导致重复计算
**错误写法**：
```python
for t in ts:
    total += screen.getData(timesteps=int(t))[0]
```
**正确写法**：
```python
data = screen.getData(timesteps=N)[0]  # 已经是累积结果
```

---

## Screen meshgrid indexing='ij'

**规则**：Screen 2D 数据的 meshgrid 必须用 `indexing='ij'`
**为什么**：默认 `'xy'` 会交换 px/py 轴，导致图像错位
**错误写法**：
```python
PX, PY = np.meshgrid(px_ax, py_ax)  # 默认 'xy'
```
**正确写法**：
```python
PX, PY = np.meshgrid(px_ax, py_ax, indexing='ij')
```

---

## TrackParticles 必须 sort=False

**规则**：不涉及按 ID 排序时，必须显式设置 `sort=False`
**为什么**：默认 `sort=True` 触发全量排序 I/O，极慢且可能生成额外 ordered 文件
```python
track = S.TrackParticles("electron", axes=["px", "py", "w"], sort=False)
```

---

## TrackParticles 返回嵌套 dict

**规则**：`sort=False` 时 `getData()` 返回嵌套 dict，不是 list
**为什么**：`getData()[0]` 会触发 KeyError
**错误写法**：
```python
data = track.getData()[0]
```
**正确写法**：
```python
data_dict = track.getData()
actual_step = data_dict['times'][0]
px = data_dict[actual_step]["px"]
```

---

## TrackParticles 多时间步防 OOM

**规则**：读取多个时间步时，循环逐步读取，不要一次性加载
**为什么**：粒子数 × 时间步过多会导致内存溢出
```python
for t in ts:
    data = track.getData(timestep=int(t))[int(t)]
```

---

## 权重属性名不同

**规则**：TrackParticles 用 `"w"`，ParticleBinning 用 `"weight"`
**为什么**：两者 API 不一致，混用会 KeyError

---

## 用 happi 不用 h5py

**规则**：后处理始终用 happi 读取数据
**为什么**：happi 对 Screen 数据做归一化，h5py 直接读出的数值不同，混用导致结果不一致
**唯一例外**：TrackParticles 极大文件（>10 GB）时可用 `iterParticles(chunksize=)`

---

## 不要硬编码模拟参数

**规则**：脚本中禁止硬编码时间步、网格数量、Screen 位置等
**为什么**：同一套脚本常被复制到不同模拟目录复用，写死参数每次都要手动修改
```python
# ✅ 从 namelist 动态读取
dt = S.namelist.Main.timestep
n_screens = len(S.namelist.DiagScreen)
```

---

## happi 对象不能 pickle

**规则**：多进程 GIF 生成时，每个 worker 独立调用 `happi.Open()`
**为什么**：happi 对象不能 pickle，无法跨进程序列化传递
```python
def render_frame(args):
    _S = happi.Open(SIM_DIR, verbose=False)  # 独立打开
    ...
```

---

## Jupyter 路径规则

**规则**：notebook 中相对路径相对于 .ipynb 所在目录
**为什么**：不是终端路径，也不是 kernel 工作目录
**错误**：`post/post.ipynb` 中写 `post/results/...` → 实际路径 `post/post/results/...`
**正确**：站在 .ipynb 文件位置写相对路径

---

## 不要硬编码 matplotlib backend

**规则**：不要在脚本中写 `matplotlib.use('Agg')`
**为什么**：让环境控制 backend，硬编码会干扰交互式环境
