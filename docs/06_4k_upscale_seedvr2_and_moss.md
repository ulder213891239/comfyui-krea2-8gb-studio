# 06｜真 4K 超分与跨模型精修指南（SeedVR2 7B / MOSS 1.1）

> 本手册覆盖 8GB 显存（RTX 4060）下 **三条互补的真 4K 放大与跨架构像素域闭环路线**，对应仓库内工作流 **`08`**、**`09`**、**`10`**。
>
> **日常纪律**：日常抽卡与定稿阶段请保持 `1088×1440` 或 `1920×1088`（或 `Plan C` `2304×1304`）；**仅在确认定稿后按需执行真 4K 超分/精修**，避免浪费算力。

---

## 1. 三套真 4K 工作流对比与选型

| 工作流文件 | 路线类型 | 8GB 显存实测耗时 | 核心优势与最适合的场景 |
| :--- | :--- | :--- | :--- |
| **`08_真4K纯像素超分_SeedVR2_7B_8G防爆版.json`** | **纯像素无重绘超分**（Apache 2.0） | 4K (`2160`) **~6–8 分钟**<br>2.5K (`1440`) **~2 分钟** | **100% 忠实保留原图一笔一画、文字、厚涂笔触与细线**，横竖方图全自动。**亮色粉彩、多人同框（工作流 `03`）、超现实海报（工作流 `04`）首选** |
| **`09_真4K万能精修_MOSS_1.1_87秒横竖一键切换.json`** | **像素域接力 + MOSS 1.1 分块重绘精修** | 横版 4K **~87 秒**<br>竖版 4K **~100 秒** | 导入任意 1K/2K 原画、立绘或老旧 SDXL 图，借助 **FLUX.2 VAE** 洗净噪点、网格纹与糊边，直出刀锋级发丝与锐利边缘，内置横竖版一键切换 |
| **`10_端到端一键真4K_Krea2起稿_MOSS精修.json`** | **Krea 2 1K 起稿 → 像素域接力 → MOSS 4K 精修** | 端到端 **~2 分 20 秒**（峰值 ≤ 7.5 GB） | 一张图跑完「起稿 + 4K 精修」全流程，内置「横竖版 4K 一键切换」与「可选画风开关」，自动同步起稿画幅与精准 8 分块尺寸 |

### 如何选择 `08 (SeedVR2)` vs `09 (MOSS 1.1)`？

- **选 `08`（SeedVR2 7B）**：画面本身线条、色彩、五官和文字已经完全满意，只想无损拉到真 4K，**不想改变任何一笔笔触或把厚涂/粉彩洗成赛璐璐**。
- **选 `09`（MOSS 1.1）**：原图分辨率较低（1K）、略带糊边/噪点/轻微网格纹，或者想给暗调概念原画/二次元立绘做一次**不到 90 秒的“锐化洗质感”**。

---

## 2. 必备自定义节点与模型清单

> 本仓库仅提供工作流与索引，**不包含任何模型权重文件**。请从官方/开源作者页面获取对应模型并按标准目录放置。

### 必备插件（`ComfyUI/custom_nodes/`）

1. [`ComfyUI-Easy-Use`](https://github.com/yolain/ComfyUI-Easy-Use) — 阶段间 `easy cleanGpuUsed` 自动清显存（8GB 显存必装）
2. [`ComfyUI_UltimateSDUpscale`](https://github.com/ssitu/ComfyUI_UltimateSDUpscale) — 工作流 `09` / `10` 的精准 8 分块重绘核心
3. [`ComfyUI-SeedVR2_VideoUpscaler`](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) — 工作流 `08` 的 SeedVR2 7B 纯像素超分核心

### 模型文件与放置路径

#### A. SeedVR2 7B 纯像素超分套件（工作流 `08`，**必须放在 `models/SEEDVR2/` 专属目录**）

| 类型 | 放置目录 | 文件名 | 说明 |
| :--- | :--- | :--- | :--- |
| **DiT 主权重** | `models/SEEDVR2/` | `seedvr2_ema_7b_fp8_e4m3fn_mixed_block35_fp16.safetensors` (~8.47 GB) | 8GB 显存实测稳跑配置：`blocks_to_swap = 32` + `swap_io_components = True` |
| **VAE** | `models/SEEDVR2/` | `ema_vae_fp16.safetensors` (~0.50 GB) | 开启编解码双分块 `tile_size = 1024`, `overlap = 128` |

> **目录避坑提醒**：两个文件必须位于 `ComfyUI/models/SEEDVR2/`（全大写目录名），否则插件识别不到本地权重会尝试联网重新下载。

#### B. MOSS 1.1 真 4K 精修套件（工作流 `09` / `10`）

| 类型 | 放置目录 | 文件名 | 说明 |
| :--- | :--- | :--- | :--- |
| **MOSS 底模** | `models/diffusion_models/` | `MiaoMiao Harem _MOSS_1.1_INT8.safetensors` (~5.0 GB) | 亦可直接替换为官方 `moss_image_sft_int8_convrot.safetensors` |
| **4 步加速 LoRA** | `models/loras/` | `moss_image_sft_4_steps_lora_v2_600_avg_rank_72_bf16.safetensors` (~0.3 GB) | **必备**，将 MOSS 精修压缩至 4 步（提速 ~5×，单图 4K 仅 ~87 秒） |
| **文本编码器** | `models/text_encoders/` | `qwen3.5_9b_w4a8_gptq.safetensors` (~6.8 GB) | `CLIPLoader` 类型选 `moss_image` |
| **VAE** | `models/vae/` | `flux2-vae.safetensors` (~0.3 GB) | FLUX.2 16ch 潜空间，洗净噪点与细微网格纹的关键 |
| **前置像素放大** | `models/upscale_models/` | `RealESRGAN_x4plus_anime_6B.pth` (~18 MB) | 像素域先放大再 `Lanczos` 锁死目标 4K 分辨率 |

> 工作流 `10` 的起稿段默认使用 `krea2_turbo_int8_convrot.safetensors`，可直接切换为本仓库推荐的 `krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors` 或 `krea2_turbo_fp8.safetensors`（可选挂载 `BArtstyle-KREA2-V2-1024.safetensors`）。

---

## 3. 8GB 显存防爆与防坑铁律

### 铁律 1：跨 VAE 严禁直连 `LATENT`（像素域接力）

Krea 2（`qwen_image_vae`）、MOSS 1.1（`flux2-vae`）与 SDXL（SDXL VAE）三者潜空间格式完全不兼容，跨生态必须走像素域接力：

```text
模型 A 采样 -> 模型 A 原生 VAEDecodeTiled -> easy cleanGpuUsed 清显存 -> 像素放大/裁剪 -> 模型 B 原生 VAEEncodeTiled + 低重绘精修
```

### 铁律 2：MOSS 精修词严禁写入“人物主体”

在工作流 `09` / `10` 的 **4K 通用材质精修词** 文本框中，**只写画质、线条、光照与材质描述**（如 `razor-sharp cel-shaded edges, crisp painterly brushstrokes, clean lighting gradients, zero noise`）。切勿把“一位少女站在中间”等主体词复制到精修词框，否则 8 分块重绘会在画面边缘凭空长出多余人物或幽灵头。

### 铁律 3：二次元人物立绘锁五官参数

使用工作流 `09` / `10` 精修竖版人物立绘时，可将 `UltimateSDUpscaleNoUpscale` 的 `denoise` 从默认 `0.32` 微调至 **`0.30`**，在保持发丝与布料锐化的同时 100% 锁定原图五官与瞳孔高光。

### 铁律 4：SeedVR2 8GB 显存与速度平衡

- **真 4K 终稿**：`resolution = 2160`（短边 2160，长边上限 `3840`，`color_correction = lab`），峰值显存约 `7.6 GB`，耗时 `6–8 分钟`。
- **快速 2.5K 预览/日常放大**：将 `resolution` 改为 **`1440`**，耗时可压缩至约 **2 分钟**。
- 16GB 系统内存机器请务必使用 [`scripts/launch_comfyui_8gb_16gb.bat`](../scripts/launch_comfyui_8gb_16gb.bat) 的 `--disable-pinned-memory --fast-disk --cache-none` 启动参数，避免在 4K 放大结束后内存驻留导致下一轮卡死。

---

## 4. 进阶扩展：多生态本地像素域闭环路线

掌握「像素域接力 + `easy cleanGpuUsed`」后，可以在 8GB 显存上零云端成本自由串联不同模型生态：

1. **Krea 2 起稿 → MOSS 1.1 / SeedVR2 真 4K**（本仓库主力路线）：发挥 Krea 2 顶级构图/多卡锁角色能力，末段按题材选 MOSS（洗质感 87s）或 SeedVR2（无损保原笔触）。
2. **Krea 2 局部无损修手 / 删残影 → 真 4K**：先按 [`docs/04_reference_multichar_swap_inpaint.md`](./04_reference_multichar_swap_inpaint.md) 在原画布用 `SetLatentNoiseMask + DifferentialDiffusion` 局部修补并无损贴回，定稿后再送 `08` 或 `09` 出 4K。
3. **SDXL (Illustrious / NoobAI) 现成角色 LoRA → Krea 2 / MOSS 洗质感直出 4K**：当某个冷门二次元角色只有 SDXL LoRA 时，先用 SDXL 3–5 秒快速出构图，再通过像素域接力交由 Krea 2 或 MOSS 1.1 低重绘（`denoise 0.30–0.42`）洗掉塑料感与糊边并直出 4K。
