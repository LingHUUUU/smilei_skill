import os
import shutil
import happi
import numpy as np
import matplotlib.pyplot as plt
import multiprocessing as mp
from PIL import Image

# =============================================================================
# 1. 目录结构配置 (遵循 BASE 规范)
# =============================================================================
# 获取当前脚本的绝对路径目录作为 BASE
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

# =============================================================================
# 2. 子进程全局变量与初始化函数
# =============================================================================
global_S = None
global_diag = None
global_extent = None
global_vmin = None
global_vmax = None

def init_worker(data_path, extent, vmin, vmax):
    """
    子进程初始化函数：每个子进程独立建立属于自己的 happi 实例，
    避免多进程同时访问同一个 HDF5 文件导致锁死或崩溃。
    """
    global global_S, global_diag, global_extent, global_vmin, global_vmax
    global_S = happi.Open(data_path, verbose=False)
    # 根据你的具体诊断编号修改，这里假定场诊断索引为 0
    global_diag = global_S.Field(0, "Ex", units=["um", "fs"])
    
    global_extent = extent
    global_vmin = vmin
    global_vmax = vmax

# =============================================================================
# 3. 单帧图像绘制核心函数
# =============================================================================
def render_frame(args):
    """
    被多进程池调用的单帧渲染任务
    """
    frame_idx, ts, current_time_fs = args
    
    # 获取该时刻的数据并进行转置 (.T) 以匹配常规视觉方向 (x为横轴, y为纵轴)
    data_Ex = global_diag.getData(timestep=ts)[0].T
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # 统一色标刻度与空间范围
    im = ax.imshow(data_Ex, origin="lower", extent=global_extent, 
                   cmap="RdBu_r", vmin=global_vmin, vmax=global_vmax)
    
    ax.set_xlabel("x ($\mu m$)")
    ax.set_ylabel("y ($\mu m$)")
    ax.set_title(f"Electric Field $E_x$ at {current_time_fs:.2f} fs")
    fig.colorbar(im, ax=ax, label="$E_x$ (Smilei units)")
    
    # 保存静态图到临时文件夹
    out_path = os.path.join(TMP_DIR, f"frame_{frame_idx:05d}.png")
    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)  # 必须关闭图表释放内存
    
    return out_path

# =============================================================================
# 4. 主程序：元数据提取、进程池调度与 GIF 合成
# =============================================================================
if __name__ == "__main__":
    print(f"正在读取模拟元数据...\n数据目录: {DATA_DIR}")
    
    # 主进程用于提取通用的元数据
    S_main = happi.Open(DATA_DIR, verbose=False)
    diag_main = S_main.Field(0, "Ex", units=["um", "fs"])
    
    # 1. 提取时间步和物理时间
    all_ts = diag_main.getTimesteps()
    if len(all_ts) == 0:
        raise ValueError("未找到 Ex 场数据，请检查数据路径或 namelist 配置。")
    
    times_dict = dict(zip(all_ts, diag_main.getTimes()))
    
    # 2. 提取物理空间范围 (Extent)
    x_axis = diag_main.getAxis("x")
    y_axis = diag_main.getAxis("y")
    extent = [x_axis[0], x_axis[-1], y_axis[0], y_axis[-1]]
    
    # 3. 确定全局统一的色标上下限
    # 建议手动指定以获得最佳对比度；此处提供自动探测第一帧极值的示例方案
    print("正在确定统一色标尺度...")
    first_frame_data = diag_main.getData(timestep=all_ts[0])[0]
    auto_vmax = np.max(np.abs(first_frame_data)) * 1.2  # 留 20% 余量
    if auto_vmax == 0: 
        auto_vmax = 0.1 # 防御初始场全为 0 的情况
        
    vmin, vmax = -auto_vmax, auto_vmax
    print(f"物理范围 Extent: {extent}")
    print(f"统一色标范围: [{vmin:.4f}, {vmax:.4f}]")
    
    # 构造任务列表
    tasks = [(idx, ts, times_dict[ts]) for idx, ts in enumerate(all_ts)]
    
    # 4. 开启多进程渲染
    num_cores = min(mp.cpu_count(), 20)  # 最大进程数控制，防止系统卡死
    print(f"启动多进程渲染，使用核数: {num_cores}，总帧数: {len(tasks)}...")
    
    image_paths = []
    # 使用 initializer 传入配置，使得各进程初始化独立 happi 对象
    with mp.Pool(processes=num_cores, initializer=init_worker, initargs=(DATA_DIR, extent, vmin, vmax)) as pool:
        for i, path in enumerate(pool.imap(render_frame, tasks)):
            image_paths.append(path)
            if (i + 1) % 10 == 0 or (i + 1) == len(tasks):
                print(f"已渲染 {i + 1}/{len(tasks)} 帧...")
                
    # 5. 合成 GIF 动图
    print("渲染完毕，正在将帧合成为完整的 GIF...")
    image_paths.sort()  # 确保按时间帧顺序合并
    frames = [Image.open(img) for img in image_paths]
    
    output_gif = os.path.join(POST_DIR, "Ex_field_evolution.gif")
    # duration 单位为毫秒，可调整帧率 (如 1000//15 代表 15 fps)
    frames[0].save(output_gif, format='GIF', append_images=frames[1:], 
                   save_all=True, duration=1000//15, loop=0)
    
    print(f"GIF 合成成功！文件已保存至: {output_gif}")
    
    # 6. 清理临时文件夹 (如果需要保留单帧图片供后续审查，可以注释掉此两行)
    print("清理临时文件夹...")
    shutil.rmtree(TMP_DIR)
    
    print("全部流程执行完毕！")