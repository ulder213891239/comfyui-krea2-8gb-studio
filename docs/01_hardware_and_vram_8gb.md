# 01｜8GB 显存 / 16GB 内存防爆红线与底层架构铁律

在 **RTX 4060 (8GB VRAM) + 16GB 系统内存** 环境下稳定运行 Krea 2（及其与 MOSS 1.1 / SDXL 的多模型联动），最关键的不是降分辨率牺牲画质，而是守住 **启动参数、显存清场、分块 VAE、跨 VAE 像素域接力** 四条硬红线。

---

## 1. 黄金启动参数（ComfyUI `>= 0.42.3`，推荐 `0.46.0+`）

### 8GB VRAM + 16GB RAM 稳妥档（推荐）

```bash
python main.py --port 8188 --use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk --cache-none
```

### 8GB VRAM + 32GB RAM 主力档

```bash
python main.py --port 8188 --use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk
```

### 每个参数解决的真实痛点

| 启动参数 | 作用与实测效果 |
| :--- | :--- |
| `--use-ck-attention` | 启用 Comfy Kitchen 原生 CUDA INT8/INT4 量化注意力算子（Windows 免装 Triton，直接解锁 Cat Tower INT4 / INT8 高速推理） |
| `--vram-headroom 0.6` | 强制给系统留出 `0.6 GB` 显存安全垫，8GB 卡峰值稳控在 `≤ 7.4 GB`，避免桌面合成器抢显存导致 CUDA OOM |
| `--disable-pinned-memory` | 关闭 ComfyUI 默认抢占 `40%` 物理内存作锁页缓存的行为（32GB 机默认会锁走 12.8GB，16GB 机直接窒息） |
| `--fast-disk` | 配合 NVMe SSD 动态映射大模型权重，大幅压低系统内存峰值 |
| `--cache-none` | **16GB 内存必备**。禁止在连续多轮生图时把上一轮的 CLIP/Model/Latent 残留在物理内存中，彻底杜绝跑 2~3 张图后系统卡死 |

---

## 2. 8GB 显存工作流节点硬约束

在 8GB 显卡上搭建任何高分辨率（`1920×1088`、`2304×1304`、`1344×2240`）或多阶段 Krea 2 工作流时，必须满足以下两条纪律：

1. **三处必插 `easy cleanGpuUsed`（来自 `ComfyUI-Easy-Use`）**：
   - `CLIPTextEncode` / `KGTextEncodeKreaImageReferencesV11` 输出之后（立刻释放 `qwen3vl_4b` 文本编码器占用的 ~5GB 显存，再加载 Diffusion 模型）；
   - `KSampler` / `SamplerCustomAdvanced` 采样完成之后（卸载 Diffusion 权重与 LoRA patch，再做 VAE 解码）；
   - 两遍工作流的 `VAEEncodeTiled` 之后（释放 VAE 再进 Pass 2 采样）。
2. **全程使用分块 VAE 编解码（`VAEDecodeTiled` / `VAEEncodeTiled`）**：
   - 推荐参数：`tile_size = 512`, `overlap = 64`, `temporal_size = 64`, `temporal_overlap = 8`。
   - 直接用普通 `VAEDecode` 解 `2304×1304` 在 8GB 显存下极易爆显存；分块解码画质无肉眼可见接缝且显存占用极低。

---

## 3. 跨模型联动的底层 VAE 铁律（严禁踩坑）

不同世代开源底座的潜空间编码格式完全不兼容：

| 模型生态 | 对应 VAE | 潜空间说明 |
| :--- | :--- | :--- |
| **Krea 2 / Qwen-Image** | `qwen_image_vae.safetensors` | Qwen 同源潜空间 |
| **MOSS 1.1 / FLUX.2** | `flux2-vae.safetensors` | 独立 16ch FLUX.2 潜空间 |
| **Illustrious / NoobAI (SDXL)** | SDXL VAE | 独立 4ch 潜空间 |

**跨 VAE 铁律**：严禁把 Krea 2 的 `LATENT` 直接连给 MOSS 1.1 或 SDXL（反之亦然）！必须严格走 **像素域接力（Pixel-Space Relay）**：

```text
模型 A 采样 -> 模型 A 原生 VAEDecodeTiled -> easy cleanGpuUsed 清显存 -> 像素缩放/超分 -> 模型 B 原生 VAEEncodeTiled + 低重绘精修
```

---

## 4. 分辨率与两阶段策略（8GB 显存甜蜜点）

| 场景类型 | 推荐分辨率 | 阶段策略 | 单图耗时（RTX 4060 8GB） |
| :--- | :--- | :--- | :--- |
| **日常主力单人立绘（竖版 3:4）** | `1088×1440` | **单 Pass** (`Cat Tower INT4` + `Turbo Sigma` 8 步) | **~95 秒**（6 步极速抽卡 **~75 秒**） |
| **亮色粉彩 / 多人同框（横版 16:9）** | `1920×1088` | **止步 Pass 1**（避免 Pass 2 过度烘焙变脏；超 2K 用纯像素超分） | **~2.5–3.5 分钟** |
| **暗金 / 逆光 / 霓虹剧场大片** | `1920×1088 → 2304×1304` | **两遍 `Plan C`**（Pass 1 混合锁构图 → Lanczos → Pass 2 单挂极光旧梦 `denoise=0.38~0.40`） | **~4.5–5 分钟** |
| **超高竖版换装 / 海报 (`0.60`)** | `1088×1792 → 1344×2240` | 单 Pass 或 `Plan C`（2.84–3.00 MP，分块 VAE 稳跑） | **~2–5 分钟** |
| **真 4K 终极精修（仅按需）** | `3840×2160` | 像素域接力至 MOSS 1.1 分块精修，或纯像素 `SeedVR2 7B`（详见 [`06_4k_upscale_seedvr2_and_moss.md`](./06_4k_upscale_seedvr2_and_moss.md)） | 仅在定稿后按需执行，日常不要默认跑 4K |

---

## 5. Windows 自动化避坑（PowerShell 5.1）

如果在 Windows 下用脚本批量提交 ComfyUI API：
- PowerShell 5.1 不支持 `&&` 命令串联（请用 `;` 并检查 `$LASTEXITCODE`）。
- 避免用 PowerShell `ConvertFrom-Json` 读写含中文节点名的工作流 JSON，统一用 Python (`encoding="utf-8"`) 处理。
