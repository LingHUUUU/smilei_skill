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
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.getcwd()

DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "../data"))
POST_DIR = os.path.join(BASE_DIR, "post")
TMP_DIR = os.path.join(POST_DIR, "tmp", "gif_Density_Track")

os.makedirs(POST_DIR, exist_ok=True)
if os.path.exists(TMP_DIR):
    shutil.rmtree(TMP_DIR)  
os.makedirs(TMP_DIR, exist_ok=True)

# =============================================================================
# 2. 子进程全局变量与初始化函数
# =============================================================================
global_S = None
global_x_edges = None
global_y_edges = None
global_dA = None
global_extent_um = None
global_vmin = None
global_vmax = None

def init_worker(data_path, x_edges, y_edges, dA, extent_um, vmin, vmax):
    global global_S, global_x_edges, global_y_edges, global_dA
    global global_extent_um, global_vmin, global_vmax
    
    global_S = happi.Open(data_path, verbose=False)
    
    global_x_edges = x_edges
    global_y_edges = y_edges
    global_dA = dA
    global_extent_um = extent_um
    global_vmin = vmin
    global_vmax = vmax

# =============================================================================
# 3. 单帧图像绘制核心函数 (忠实原始打点投影)
# =============================================================================
def render_frame(args):
    frame_idx, ts, current_time_fs = args
    
    diag_track = global_S.TrackParticles("electron", 
                                         axes=["x", "y", "w"], 
                                         timesteps=ts, 
                                         sort=False)
    
    data_dict = diag_track.getData()
    density_2d = np.zeros((len(global_x_edges)-1, len(global_y_edges)-1))
    
    if len(data_dict['times']) > 0:
        actual_step = data_dict['times'][0]
        p_data = data_dict[actual_step]
        
        # 原始打点投影
        hist, _, _ = np.histogram2d(p_data['x'], p_data['y'], 
                                    bins=[global_x_edges, global_y_edges], 
                                    weights=p_data['w'])
        
        density_2d = hist / global_dA
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    im = ax.imshow(density_2d.T, origin="lower", extent=global_extent_um, 
                   cmap="viridis", vmin=global_vmin, vmax=global_vmax,
                   )
    
    ax.set_xlabel("x ($\mu m$)")
    ax.set_ylabel("y ($\mu m$)")
    ax.set_title(f"Raw Projected Electron Density ($n_e/n_c$) at {current_time_fs:.1f} fs")
    fig.colorbar(im, ax=ax, label="Density")
    
    out_path = os.path.join(TMP_DIR, f"frame_{frame_idx:05d}.png")
    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig) 
    
    return out_path

# =============================================================================
# 4. 主程序：元数据提取、极值探测与 GIF 合成
# =============================================================================
if __name__ == "__main__":
    print(f"正在读取模拟元数据...\n数据目录: {DATA_DIR}")
    
    S_main = happi.Open(DATA_DIR, verbose=False)
    
    # --- 1. 获取物理参考常数 ---
    omega0 = S_main.namelist.Main.reference_angular_frequency_SI
    c = 299792458.0
    Tr = 1.0 / omega0
    Lr = c / omega0
    fs_sim = 1e-15 / Tr
    um_sim = 1e-6 / Lr
    
    Lx_norm = S_main.namelist.Main.grid_length[0]
    Ly_norm = S_main.namelist.Main.grid_length[1]
    
    # --- 2. 构造投影网格 ---
    nx_bins, ny_bins = 4000, 3000
    x_edges = np.linspace(0, Lx_norm, nx_bins + 1)
    y_edges = np.linspace(0, Ly_norm, ny_bins + 1)
    
    dA_norm = (x_edges[1] - x_edges[0]) * (y_edges[1] - y_edges[0])
    extent_um = [0, Lx_norm / um_sim, 0, Ly_norm / um_sim]
    
    # --- 3. 直接通过 TrackParticles 诊断读取时间步序列 ---
    print("正在扫描 TrackParticles 诊断元数据...")
    diag_track_meta = S_main.TrackParticles("electron")
    all_ts = diag_track_meta.getTimesteps()
    
    if len(all_ts) == 0:
        raise ValueError("未检测到有效的 TrackParticles 进度！")
    
    print(f"解析到共 {len(all_ts)} 个时间步记录。即将提取并投影...")
    
    # --- 4. 确定统一色标极值 ---
    test_ts = all_ts[0]
    test_diag = S_main.TrackParticles("electron", axes=["x", "y", "w"], timesteps=test_ts, sort=False)
    test_data = test_diag.getData()[test_ts]
    
    test_hist, _, _ = np.histogram2d(test_data['x'], test_data['y'], 
                                     bins=[x_edges, y_edges], weights=test_data['w'])
    test_density = test_hist / dA_norm
    
    vmin = 0.0
    # 由于没有平滑，原始网格的散斑极值可能极高，强烈建议用 99.9% 分位数压制本底噪点
    auto_vmax = np.percentile(test_density, 99.9)
    vmax = auto_vmax if auto_vmax > 0.01 else 0.5 
    
    print(f"绘图物理范围 (um): {extent_um}")
    print(f"自动锁定色标范围: [{vmin:.4f}, {vmax:.4f}]")
    
    # --- 5. 构造任务并启动进程池 ---
    dt = S_main.namelist.Main.timestep
    tasks = [(idx, ts, ts * dt / fs_sim) for idx, ts in enumerate(all_ts)]
    num_cores = min(mp.cpu_count(), 20)
    
    print(f"启动多进程渲染，使用核数: {num_cores}...")
    image_paths = []
    
    with mp.Pool(processes=num_cores, initializer=init_worker, 
                 initargs=(DATA_DIR, x_edges, y_edges, dA_norm, extent_um, vmin, vmax)) as pool:
        for i, path in enumerate(pool.imap(render_frame, tasks)):
            image_paths.append(path)
            if (i + 1) % 10 == 0 or (i + 1) == len(tasks):
                print(f"已打点投影并渲染 {i + 1}/{len(tasks)} 帧...")
                
    # --- 6. 合成 GIF 动图 ---
    print("渲染完毕，正在合并为 GIF 动图...")
    image_paths.sort() 
    frames = [Image.open(img) for img in image_paths]
    
    output_gif = os.path.join(POST_DIR, "Raw_Electron_Projected_Density.gif")
    frames[0].save(output_gif, format='GIF', append_images=frames[1:], 
                   save_all=True, duration=1000//15, loop=0)
    
    print(f"投影 GIF 合成成功！文件已保存至: {output_gif}")
    
    shutil.rmtree(TMP_DIR)
    print("全部流程执行完毕！")