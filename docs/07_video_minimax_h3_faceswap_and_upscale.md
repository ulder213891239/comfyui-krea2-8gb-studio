# 07｜8GB 显存视频生成、换装、换脸与超分实战指南（MiniMax H3 / HyperSwap / SeedVR2）

> 本手册覆盖 **RTX 4060 (8GB VRAM) + 16GB RAM** 上完整的本地视频生产流水线，对应仓库内工作流 **`11`–`17`**：
> - **原生音画同步视频生成（T2V / I2V）**：MiniMax H3 `W4A8 ConvRot` + `ClipProj 4B`（显存由 ~15.7 GB 降至 ~5 GB，~2 分钟直出 24fps 视频 + 立体声音频）
> - **视频换装 & 双路线视频换脸**：首帧锚定 `Ref2VA`（全头重打光 / 换装） + 自研轻量 `HyperSwap 256`（38 秒原生 1080p 零损商品换脸）
> - **视频无损超分**：复用 `SeedVR2 7B FP8`，8GB 显存防 Windows GPU TDR 驱动重置安全预设，自动保留原帧率与原音轨

---

## 1. 七套视频工作流总览与选型（`11`–`17`）

| 编号 & 文件名 | 核心任务 | 技术栈 | RTX 4060 8GB 实测规格与耗时 |
| :--- | :--- | :--- | :--- |
| **`11_MiniMaxH3_文生视频_T2V_8G_W4A8_双模式外置LoRA.json`** | **文生视频 + 原生立体声** | `fl2va W4A8` + `ClipProj 4B` + Turbo/20 步双模式 + 外置 LoRA 槽位 | **`~126 秒`**（`864×480` 0.4MP / 3s / 73 帧 @ 24fps，8 步 Turbo `res_multistep`） |
| **`12_MiniMaxH3_图生视频_I2V_8G_W4A8_双模式外置LoRA.json`** | **首尾帧图生视频 + 原生立体声** | `fl2va W4A8` + `ClipProj 4B` + Turbo/20 步双模式 + 外置 LoRA 槽位 | **`~2 分钟`**（8 步 Turbo）或切 20 步 `euler` 高质精出 |
| **`13_MiniMaxH3_视频换装_Ref2VA_8G_首帧锚定Turbo8步.json`** | **动作驱动视频换装** | `ref2va W4A8` + `Add Guide (frame_idx=0)` + `ref2v Turbo 8 步` | **~2–3 分钟**（推荐 2 步法：先用工作流 `02` 换好第 0 帧，从 `0.00s` 钉死新衣） |
| **`14_MOSS_Edit_视频第0帧自动换脸_39秒.json`** | **视频第 0 帧自动抽取 + 换脸** | `MOSS 1.1 INT8` + `moss_image_edit_lora` + `4 步加速 LoRA` | **`~39 秒`**（6 步 / `CFG 1.0`），输出直接喂给工作流 `15` 的 `<Picture 1>` |
| **`15_MiniMaxH3_电商视频换脸_Ref2VA_双图首帧精修版.json`** | **全头重打光 / 大转头视频换脸** | `ref2va W4A8` + 首帧锚定 `<Picture 1>` + 高清脸特写 `<Picture 2>` | **~2–3 分钟**（需配合 `14`，适合需要连带改变发型/光影融合的场景） |
| **`16_HyperSwap256_1080p极速电商视频换脸_38秒.json`** | **原生 1080p 极速无损商品换脸** | `ComfyUI-HyperSwap-Lite`（`HyperSwap 256` + `XSeg2` + `GPEN-512`） | **`~38 秒`**（3s 1080p / 73 帧）；**100% 原始商品/服装/Logo/音轨零改动**，支持 15–60s 长视频 |
| **`17_视频一键超分_SeedVR2_7B_8G防TDR安全档.json`** | **视频一键超分（保留 FPS & 原声）** | `SeedVR2 7B FP8`（`BlockSwap=32`）+ `ema_vae_fp16`（512/64 分块） | **720p TDR 安全档**（`720/1280`, `batch=5`, `overlap=2`），直接复用工作流 `08` 权重 |

---

## 2. 8GB 显存跑通 MiniMax H3 的三大核心突破

官方 MiniMax H3 默认依赖 **Qwen3-VL-32B** 文本编码器（NVFP4 也要 ~15.7 GB）与超大 BF16/INT8 DiT，在 8GB 显存 + 16GB 内存机器上几乎无法运行。本仓库通过三层组合实现 8GB 稳定出片：

1. **轻量文本编码投影（`ComfyUI-ClipProj`）**：
   - 直接复用 Krea 2 已有的 **`qwen3vl_4b_fp8_scaled.safetensors`**（4.88 GB），搭配 `ClipProjApply` 加载 **`mmh3-4b-ClipProj-v3.1-mlp.safetensors`**（0.47 GB），将 4B 隐藏状态（2560 维）投影至 H3 所需的 32B 条件空间（5120 维）。
   - 文本编码器占用从 **~15.7 GB 骤降至 ~5.3 GB**，且遵循 `v3.1` 多语言语音校准（中/英/多语种口型与发音大幅改善）。
   - **单卡 8GB 铁律**：务必使用 ComfyUI 原生 **`CLIPLoader (type=krea2)` → `ClipProjApply`**，**切勿使用 `ClipProj Loader (all-in-one)` 的 `resident` 常驻模式**！原生加载器会在编码完毕后自动将 4B 卸载回内存，把整张 8GB 显存留给 DiT 采样。
2. **W4A8 ConvRot 剪枝量化 DiT**：
   - 使用社区 `asym_w4a8_int8` 量化剪枝版 `minimax_h3_fl2va_pruned-w4a8_convrot_pruned.safetensors` 与 `minimax_h3_ref2va_pruned-w4a8_convrot_pruned.safetensors`（各 11.68 GB），配合 ComfyUI `>= 0.46.0` 原生 `comfy_kitchen` 内核与 `--disable-pinned-memory --fast-disk --cache-none` 启动参数平稳流式推理。
3. **8 步 Turbo 加速 LoRA**：
   - 挂接 `minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors`（T2V/I2V）或 `minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors`（Ref2VA），将 20 步采样压至 **8 步**，3 秒 `864×480` 原生音画视频实测仅需 **~126 秒**。

---

## 3. 必备自定义节点与模型清单

> **本仓库严禁也不包含任何 `.safetensors` / `.onnx` 模型权重文件**，请前往以下官方/开源作者主页获取并按对应目录存放。

### A. 新增自定义节点（`ComfyUI/custom_nodes/`）

1. **[`nicolab28/ComfyUI-ClipProj`](https://github.com/nicolab28/ComfyUI-ClipProj)**（版本需 `>= 0.1.13`，支持 `-v3.1-mlp` 权重）— 提供 `ClipProjApply` 节点（无额外 pip 依赖）。
2. **`ComfyUI-HyperSwap-Lite`**（已随本仓库内置于 [`custom_nodes/ComfyUI-HyperSwap-Lite/`](../custom_nodes/ComfyUI-HyperSwap-Lite/)）— 直接复制到 `ComfyUI/custom_nodes/` 并确保安装 `onnxruntime-gpu` 与 `opencv-python`，详见其 [README](../custom_nodes/ComfyUI-HyperSwap-Lite/README.md)。
3. **[`numz/ComfyUI-SeedVR2_VideoUpscaler`](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler)** — 工作流 `17` 视频超分（与工作流 `08` 共用）。

### B. 模型权重与标准放置路径

| 模块 | 放置目录 | 文件名 | 参考下载源 |
| :--- | :--- | :--- | :--- |
| **H3 T2V / I2V DiT (W4A8)** | `models/diffusion_models/` | `minimax_h3_fl2va_pruned-w4a8_convrot_pruned.safetensors` | [Winnougan/MiniMax-H3-INT4_Convrot_ComfyUI](https://huggingface.co/Winnougan/MiniMax-H3-INT4_Convrot_ComfyUI) 或 [koongrizzly/MiniMax_H3_int4_W4A8_ConvRot_Pruned](https://huggingface.co/koongrizzly/MiniMax_H3_int4_W4A8_ConvRot_Pruned) |
| **H3 Ref2VA DiT (W4A8)** | `models/diffusion_models/` | `minimax_h3_ref2va_pruned-w4a8_convrot_pruned.safetensors` | 同上（视频换装 `13` 与 Ref2VA 换脸 `15` 专用） |
| **4B 文本编码器** | `models/text_encoders/` | `qwen3vl_4b_fp8_scaled.safetensors` | 直接复用 Krea 2 已有权重（[Comfy-Org/Krea-2](https://huggingface.co/Comfy-Org/Krea-2)） |
| **ClipProj v3.1 投影矩阵** | `models/clip_projections/` | `mmh3-4b-ClipProj-v3.1-mlp.safetensors` | [NicoLab28/ClipProj-MiniMax-H3](https://huggingface.co/NicoLab28/ClipProj-MiniMax-H3) |
| **H3 视频 VAE** | `models/vae/` | `minimax_h3_video_vae_int8_convrot.safetensors` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3) |
| **H3 音频 VAE** | `models/vae/` | `minimax_h3_audio_vae_fp32.safetensors` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3) |
| **H3 FL2V 8 步 Turbo LoRA** | `models/loras/` | `minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3) / [lightx2v/Minimax-h3-Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo) |
| **H3 Ref2V 8 步 Turbo LoRA** | `models/loras/` | `minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3) / [lightx2v/Minimax-h3-Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo) |
| **HyperSwap 5 件套 ONNX** | `models/hyperswap/` | `hyperswap_1a_256.onnx`、`retinaface_10g.onnx`、`arcface_w600k_r50.onnx`、`xseg_2.onnx`、`gpen_bfr_512.onnx` | FaceFusion 官方仓库（详见 [`ComfyUI-HyperSwap-Lite/README.md`](../custom_nodes/ComfyUI-HyperSwap-Lite/README.md)） |
| **SeedVR2 7B / MOSS 1.1** | `models/SEEDVR2/` & `models/diffusion_models/` | 同工作流 `08` / `09` 已有权重 | 详见 [`docs/06_4k_upscale_seedvr2_and_moss.md`](./06_4k_upscale_seedvr2_and_moss.md) |

---

## 4. MiniMax H3 实战参数、双模式与提示词规范

### A. 帧数网格（`17k + 5` @ 24fps）

工作流内置 `ComfyMathExpression` 自动将输入秒数对齐到 H3 原生 `17k + 5` 帧块网格：

```text
frames = max(5, round(sec * 24)) + (5 - (max(5, round(sec * 24)) % 17)) % 17
```

- **`3s` → `73 帧`（`3.04s`）**：8GB 显存默认安全起手档，抽卡极快（~2 分钟）。
- **`5s` → `124 帧`（`5.17s`）**：官方训练甜点档，镜头调度与口播节奏更从容。

### B. 分辨率阶梯（`ResolutionSelector`, `multiple=32`）

| 像素档位 | 16:9 尺寸 | 9:16 尺寸 | 建议用途 |
| :--- | :---: | :---: | :--- |
| **`0.4 MP`** *(默认)* | `864 × 480` | `480 × 864` | 8GB 显存最快最稳起手档（~126 秒），确认运镜后再升档或超分 |
| **`0.5 MP`** | `960 × 544` | `544 × 960` | 细节进阶档 |
| **`0.6 MP`** | `1056 × 608` | `608 × 1056` | Ref2VA 换装/换脸推荐档，更贴近 H3 768p 蒸馏区间 |
| **`0.98 MP`** *(上限)* | `1344 × 768` | `768 × 1344` | 8GB 显存不建议直出，建议 `0.4–0.5 MP` + 工作流 `17` SeedVR2 超分 |

### C. 双模式开关与外置自定义 LoRA 槽位（工作流 `11` / `12`）

工作流 `11`（T2V）与 `12`（I2V）的外层 Subgraph 面板均已内置双模式切换与外置 LoRA 槽位：

1. **极速抽卡模式（默认）**：`turbo_mode = True`（8 步）+ `sampler_name = res_multistep` + `content_lora_strength = 0.0`。
2. **高质精出 / 外置 LoRA 全细节模式**：`turbo_mode = False`（20 步）+ `sampler_name = euler`；挂载任意自定义画风/动作/内容 LoRA 时，在 `content_lora_name` 下拉选择模型并将 `content_lora_strength` 调至 **`0.85`**（若同时开启 Turbo 8 步，外置 LoRA 建议降至 **`0.65–0.75`**）。

> **设计细节**：外置 LoRA 槽位默认选中已安装的 Turbo LoRA 文件名但权重设为 `0.0`（ComfyUI 在 `strength_model == 0` 时直接短路返回原模型，零计算开销），保证新用户首次导入即可直接通过输入校验运行，不报错。

### D. 音画同步提示词模板

将画面风格、镜头语言、与实际时长匹配的分镜时间轴以及 `Audio:` 声景合并写入同一段提示词：

```text
Realistic live-action cinematic film, 35mm anamorphic lens, shallow depth of field,
rain-soaked neon cyber-noir alley at night, steam rising from street vents.
Storyboard:
[0s-1.5s] Low-angle tracking shot gliding forward over wet asphalt as neon kanji reflections ripple in puddles.
[1.5s-3s] Smooth tilt up onto a lone figure in a dark trench coat turning slightly under an umbrella, rain droplets catching cyan and amber rim light.
Audio: Steady rainfall tapping on the umbrella and pavement, distant low city hum, faint rhythmic synth bass fading in.
```

---

## 5. 视频换装与双路线视频换脸决策指南

### A. 电商/实拍视频换脸：`16 (HyperSwap)` vs `14 + 15 (MOSS + Ref2VA)`

| 维度 | `16` HyperSwap 256 极速路线 *(常规首选)* | `14 + 15` MOSS 首帧 + Ref2VA 路线 |
| :--- | :--- | :--- |
| **耗时（3 秒片段）** | **`~38 秒`**（原生 1080p / 73 帧） | `39 秒`（首帧）+ `~2–3 分钟`（视频生成） |
| **商品 / 服装 / Logo 还原** | **100.00% 原始像素零改动** | 重绘生成，细小包装文字可能轻微变形 |
| **视频时长上限** | **无硬限制**（15s / 30s / 60s 均可稳定跑） | 建议 3–5 秒切片 |
| **遮挡与光影表现** | `XSeg2` 自动避让手/商品/发丝 + LAB 肤色匹配 | 全头重打光、可同步改发型/大幅转头融合 |
| **推荐场景** | **90% 电商带货、口播、长视频、严格保商品文字** | 需要连带换发型、重塑头肩光影的短镜头 |

### B. 动作驱动视频换装（工作流 `13` 两步法）

直接扔单张衣服平铺图给 Ref2VA 往往会出现前 0.5 秒旧衣残留或边缘闪烁。**推荐两步法**：
1. 截取原动作视频第 0 帧，先用本仓库图像工作流 **`02_零冲突换装_1B_Swap_头身解耦4卡.json`**（或 MOSS Edit）把第 0 帧干净换好装。
2. 将换好装的第 0 帧作为 `<Picture 1>` 传入工作流 `13`（已同时接入 `Ref2VA` 与 `MiniMaxH3AddGuide (frame_idx=0)`），从 `0.00s` 在潜空间钉死目标服装与人脸，再由 `<Video 1>` 驱动整段动作与原声。

---

## 6. 8GB 显存血泪避坑清单（实测必读）

1. **⚠️ SeedVR2 视频超分（工作流 `17`）严禁 1080p + `batch_size=5` 组合**
   - 在 RTX 4060 8GB 上同时设置 `resolution = 1080 / 1920` 与 `batch_size = 5` 会导致 3D Attention 峰值显存溢出并触发 **Windows GPU 驱动 TDR 重置（屏幕黑屏闪一下、DWM 重启）**。
   - **安全预设**：保持工作流 `17` 默认的 **`720 / 1280` + `batch_size = 5` + `temporal_overlap = 2` + `blocks_to_swap = 32`**（3D Attention 显存仅为 `1080p×5` 的约 1/5，实测稳跑）。若确需 1080p，务必先将 `batch_size` 降至 **`1`** 且 `temporal_overlap = 0`。
2. **⚠️ MOSS 第 0 帧换脸（工作流 `14`）必须保留 4 步加速 LoRA**
   - 保持 `moss_image_sft_4_steps_lora_v2` + `6 steps` + `CFG 1.0`（实测 **~39 秒**）。切回 `20 steps / CFG 4.0` 在 8GB 双图参考模式下耗时会暴涨至 **~39 分钟**。
3. **⚠️ `ComfyUI-ClipProj` 单卡严禁使用 `resident` 常驻加载器**
   - 8GB 单卡必须用标准 `CLIPLoader(type=krea2)` → `ClipProjApply`，让 ComfyUI 在文本编码后自动把 4B 卸载出显存；用 `resident` 锁死 4B 会白白吃掉 ~5 GB 显存导致 DiT 疯狂换页降速甚至 OOM。
4. **⚠️ API 批量提交 Subgraph 工作流注意事项**
   - 工作流 `11` / `12` 为便于 ComfyUI 前端一键切换参数，采用了前端 Subgraph 封装。若通过脚本向 `POST /prompt` 提交 API 任务，请先将 Subgraph 展平为标准节点图（`ResolutionSelector` → `CLIPLoader` → `ClipProjApply` → `MiniMaxH3ImageToVideo` → `UNETLoader` → `LoraLoaderModelOnly` → `SamplerCustomAdvanced` → `VAEDecode` + `VAEDecodeAudio` → `CreateVideo` → `SaveVideo`）。
