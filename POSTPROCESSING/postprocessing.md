# 后处理

1. 阅读 [postprocessing_notes.md](postprocessing_notes.md) 中的踩坑经验（getData 返回值、timesteps 复数、数据轴方向等）。
2. 先读取项目的 `input.py`，了解模拟几何、诊断配置、密度分布等参数。
3. 当需要读取诊断数据时，阅读 [TEMPLATES/POSTPROCESSING/reading_diags.py](../TEMPLATES/POSTPROCESSING/reading_diags.py)。
4. 当需要绘制场图或生成 GIF 时，阅读 [TEMPLATES/POSTPROCESSING/plot_fields.py](../TEMPLATES/POSTPROCESSING/plot_fields.py)。
5. 当需要绘制粒子相空间时，阅读 [TEMPLATES/POSTPROCESSING/plot_tracks.py](../TEMPLATES/POSTPROCESSING/plot_tracks.py)。
6. 对于 happi API 细节，根据 [SOURCES 索引](../SOURCES/sources_index.md) 选择性阅读 SOURCES 中 happi 部分。
