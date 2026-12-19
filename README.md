# ComfyUI Krea 2 — 8GB 显存实战工作流与避坑指南

> 在 **RTX 4060 (8GB VRAM) + 16GB RAM** 上跑出剧场版 2D 动漫主视觉、多角色零串色同框、头身解耦无冲突换装、美术馆级超现实海报，以及 **MiniMax H3 原生音画视频生成、视频换装、38 秒 1080p 电商换脸与 SeedVR2 防 TDR 视频超分** 的完整实战经验库。

本项目整理自数百次真实 A/B 对比测试，包含 **17 套即插即用 ComfyUI 工作流 JSON**（7 套 Krea 2 生图/参考图/换装工作流 + 3 套真 4K 超分与 MOSS 精修工作流 + **7 套 MiniMax H3 / HyperSwap / SeedVR2 视频全流程工作流**）、**7 篇深度避坑手册**、**自研轻量节点 `ComfyUI-HyperSwap-Lite`**、**7 组完整「参考图 + 提示词 → 成图」对照展示集（[`examples/SHOWCASE.md`](examples/SHOWCASE.md)）**、**CLI 自动化脚本** 以及可直接装进 AI Coding Agent 的 **通用版 Skill**。所有耗时与显存数据均基于本地 8GB 显卡实测，无云端 API 依赖。

---

## 核心亮点与实测数据

| 维度 | 常规配置 | 本项目实战方案 | 收益 |
| :--- | :--- | :--- | :--- |
| **8GB 显存单图耗时** (`1088×1440`, 7 LoRA) | Official FP8 + 12 步 `simple`：**~250 秒** | **Cat Tower INT4** (`7.50 GB`) + **Turbo Sigma `er_sde` 8 步**：**~95 秒** | **提速 2.63×**，画质零下降（6 步极速抽卡仅 **75 秒**） |
| **16GB 内存防 OOM** | 默认启动易爆内存卡死 | `--use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk --cache-none` + 节点间 `easy cleanGpuUsed` | 8GB 显存稳控 **≤7.4 GB**，16GB 内存连续跑图不崩 |
| **单人/多人参考图** | 单卡高权重易多肢体；多卡易串色/过烘 | `krea-reference` V11 **1B 双卡** / **1B-Multi 4 角色 6 卡防过烘单 Pass** | 4 人同框零串色，亮色粉彩画质更通透且耗时减半 |
| **无冲突换装** | 两张全身图硬塞导致旧衣打架+换脸 | **1B-Swap 头身解耦 4 卡**（仅头部卡 `1.00` + 颈下服装卡 `0.72` + 构图 + 光影） | 零旧衣残留、零换脸漂移 |
| **风格边界突破** | 二次元 LoRA 叠挂压死非动漫风格 | **NeoObscura 1.15 低布局锁**（单挂 `1.15` + V11 释放布局与画风） | 从动漫白底立绘直接转化为红黑分割超现实厚涂海报 |
| **局部修手 / 清除幽灵** | 盲裁局部重绘导致物体膨胀失真 | **全画布原尺寸 `SetLatentNoiseMask + DifferentialDiffusion` + 原图无损贴回** | 100% 保留未遮罩区域像素，零接缝修复手指与角落残影 |
| **真 4K 超分与精修** | 4K 放大易爆显存或重绘跑偏 | **双路线互补**：`SeedVR2 7B` 纯像素无损 4K（`BlockSwap=32`） + `MOSS 1.1` 8 分块 4 步精修（~87 秒，横竖一键切换） | 8GB 显存稳控 **≤7.6 GB**，兼顾 100% 保原笔触与刀锋级洗质感 |
| **8GB 原生音画视频** (`MiniMax H3`) | 官方 32B CLIP 需 ~15.7 GB 显存无法运行 | **`W4A8 ConvRot` + `ClipProj 4B v3.1` + 8 步 Turbo**（支持双模式与外置 LoRA 槽位） | 文本编码压至 **~5 GB**，3 秒 `864×480` 24fps + 立体声音频仅需 **~126 秒** |
| **电商视频换脸 & 换装** | 扩散换脸慢且易糊商品文字；单图换装前 0.5 秒残留旧衣 | **双路线**：`HyperSwap 256`（`XSeg2 + GPEN-512`）38 秒原生 1080p 换脸；`MOSS 首帧 + Ref2VA` 全头重打光/换装 | **~38 秒**直出 1080p，商品/Logo/音轨 **100% 无损**，支持 15–60s 长视频 |
| **视频一键超分** (`SeedVR2 7B`) | `1080p + batch=5` 易触发 Windows GPU 驱动 TDR 重置 | **720p TDR 安全档**（`720/1280`, `batch=5`, `overlap=2`, `BlockSwap=32`） | 自动保留原帧率与原音轨，时序防闪屏且 8GB 显卡稳跑不掉驱动 |

---

## 实测样张展示（均由本地 RTX 4060 8GB 直出）

> 👉 **查看全部 7 组「输入参考图 + 完整提示词 → 成图」逐一对照**：[**`examples/SHOWCASE.md`**](examples/SHOWCASE.md)（所有提示词源码在 [`examples/prompts/`](examples/prompts/)，参考卡在 [`examples/references/`](examples/references/)）

| ⚡ 95 秒极速主力：`Cat Tower INT4` + `Hybrid+Polish` (8 步) | 🦇 暗黑哥特深度：`DaSiWa V3 INT8` + `Hybrid+Polish` (210s) |
| :---: | :---: |
| <img src="assets/01_cattower_int4_95s_8step_angel.webp" width="420" /> | <img src="assets/02_dasiwa_v3_int8_gothic_throne.webp" width="420" /> |
| *工作流 `01`：`1088×1440`，7 LoRA，Turbo Sigma `er_sde` 8 步，**95.2 秒*** · [参考图 & 提示词](examples/SHOWCASE.md#case-1) | *暗金天鹅绒与哥特光影首选底模（切底模即可复用工作流 `01`）* · [参考图 & 提示词](examples/SHOWCASE.md#case-2) |

| 🃏 暗金逆光两遍：`1B` 双卡 + `Plan C` (`1440×1920`) | 🎨 超现实厚涂海报：`NeoObscura 1.15` + V11 低布局锁 |
| :---: | :---: |
| <img src="assets/03_planC_1B_dualcard_tarot.webp" width="420" /> | <img src="assets/05_neoobscura_115_poster.webp" width="420" /> |
| *工作流 `05` 配方：Pass 1 混合锁结构，Pass 2 单挂极光旧梦上釉* · [参考图 & 提示词](examples/SHOWCASE.md#case-3) | *工作流 `04`：打破动漫立绘束缚的红黑视觉分割海报* · [参考图 & 提示词](examples/SHOWCASE.md#case-5) |

| 🌙 夜景清透质感：`Cat Tower INT4` + `Hybrid+Polish` | 👗 头身解耦零冲突换装：`1B-Swap` 4 卡 (`1344×2240`) |
| :---: | :---: |
| <img src="assets/06_cattower_int4_moonlit_flute.webp" width="420" /> | <img src="assets/07_1B_swap_head_body_decoupled.webp" width="335" /> |
| *月夜竹林与金线刺绣细节，INT4 量化下依旧保持极高锐度* · [参考图 & 提示词](examples/SHOWCASE.md#case-6) | *工作流 `02`：仅头部卡 `1.00` + 颈下服装卡 `0.72`，零旧衣/换脸冲突* · [解耦对照 & 提示词](examples/SHOWCASE.md#case-7) |

### 👥 4 角色 6 卡同框：`1B-Multi` 防过度烘焙单 Pass (`1920×1088`)

<p align="center">
  <img src="assets/04_1B_multi_4char_6card_singlepass.webp" width="860" />
</p>

*工作流 `03`：4 张纯白底角色卡（各 `0.90`）+ `Balance strong cards = off`，A/B 实测证明亮色粉彩多人场景**止步 Pass 1** 比任何两遍重绘更通透、线条更细腻。→ [查看 4 角色参考卡与完整提示词](examples/SHOWCASE.md#case-4)*

---

## 仓库目录结构

```text
comfyui-krea2-8gb-studio/
├── docs/                                         # 7 篇实测避坑与方法论文档
│   ├── 01_hardware_and_vram_8gb.md               # 8G 显存 / 16G 内存启动红线 & 跨 VAE 像素域铁律
│   ├── 02_speed_and_models_benchmark.md          # 250s -> 95s 极速方案 & 底模实测横评
│   ├── 03_lora_recipes_and_ab_tests.md           # LoRA 配方矩阵、Turbo 低权重法则与淘汰清单
│   ├── 04_reference_multichar_swap_inpaint.md    # V11 单人 / 4人同框 / 头身解耦换装 / 草图 / 无痕修手
│   ├── 05_prompt_engineering_cfg1.md             # Krea 2 (cfg=1.0) 美术导演级长提示词指南
│   ├── 06_4k_upscale_seedvr2_and_moss.md         # 真 4K 双路线超分（SeedVR2 7B / MOSS 1.1）与跨生态闭环
│   └── 07_video_minimax_h3_faceswap_and_upscale.md # MiniMax H3 音画视频 / 换装 / HyperSwap 换脸 / 视频超分指南
├── custom_nodes/
│   └── ComfyUI-HyperSwap-Lite/                   # 自研纯 ONNX GPU 极速换脸 V3 节点（38s 1080p，零损商品）
├── examples/                                     # 7 组完整「参考图 + 提示词 → 成图」对照示例
│   ├── SHOWCASE.md                               # 图文对照展示页（含可折叠完整提示词）
│   ├── references/                               # 9 张原创角色/风格 WebP 参考卡 + 3 张 SVG 裁剪/布局示意占位卡
│   └── prompts/                                  # 7 份完整 UTF-8 提示词 .txt 源码
├── workflows/                                    # 17 套 ComfyUI 工作流 JSON（内置中文节点说明）
│   ├── 01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json
│   ├── 02_零冲突换装_1B_Swap_头身解耦4卡.json
│   ├── 03_多人同框_1B_Multi_4角色6卡_防过烘单Pass.json
│   ├── 04_超现实厚涂海报_NeoObscura_115_低布局锁.json
│   ├── 05_planC_暗金逆光两遍_2304.json
│   ├── 06_planB_明亮粉彩单遍_1920.json
│   ├── 07_HybridPolish_CatTowerINT4_默认单遍.json
│   ├── 08_真4K纯像素超分_SeedVR2_7B_8G防爆版.json
│   ├── 09_真4K万能精修_MOSS_1.1_87秒横竖一键切换.json
│   ├── 10_端到端一键真4K_Krea2起稿_MOSS精修.json
│   ├── 11_MiniMaxH3_文生视频_T2V_8G_W4A8_双模式外置LoRA.json
│   ├── 12_MiniMaxH3_图生视频_I2V_8G_W4A8_双模式外置LoRA.json
│   ├── 13_MiniMaxH3_视频换装_Ref2VA_8G_首帧锚定Turbo8步.json
│   ├── 14_MOSS_Edit_视频第0帧自动换脸_39秒.json
│   ├── 15_MiniMaxH3_电商视频换脸_Ref2VA_双图首帧精修版.json
│   ├── 16_HyperSwap256_1080p极速电商视频换脸_38秒.json
│   └── 17_视频一键超分_SeedVR2_7B_8G防TDR安全档.json
├── scripts/
│   ├── run_krea2.py                              # CLI 命令行一键提交/查询脚本（支持自定义地址与配方）
│   ├── export_workflows.py                       # 从配方自动导出 ComfyUI UI 格式工作流 JSON
│   └── launch_comfyui_8gb_16gb.bat               # Windows 8GB 显存 + 16GB 内存防爆启动脚本模板
└── agent-skill/
    └── comfyui-krea2-studio/SKILL.md             # AI Agent（Claude Code / Antigravity / Cursor）通用版 Skill
```

---

## 快速上手（5 分钟跑通）

### 1. 环境与必备插件

- **ComfyUI 版本**：建议 `>= 0.46.0`（支持 `comfy_kitchen` CUDA INT4/INT8 量化加速）
- **必备自定义节点**（放进 `ComfyUI/custom_nodes/`）：
  1. [`ComfyUI-Easy-Use`](https://github.com/yolain/ComfyUI-Easy-Use) — 提供 `easy cleanGpuUsed`，8GB 显存不爆的核心护栏
  2. [`krea-reference`](https://github.com/kgilper/krea-reference) — V11 多图参考卡（单人、多人同框、头身解耦换装核心）
  3. [`ComfyUI-Krea2-Enhancer`](https://github.com/K3nt3L/ComfyUI-Krea2-Enhancer) — 提供 `Krea2TurboReferenceSigmaSchedulerFromLatent`（95 秒提速核心）与 `Krea2T-Enhancer-Advanced`
  4. *(可选)* [`comfyui-krea2-controlnetPlus`](https://github.com/tori29umai0123/comfyui-krea2-controlnetPlus) — 手绘草图/轮廓构图引导
  5. *(真 4K / 视频超分可选)* [`ComfyUI-SeedVR2_VideoUpscaler`](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) — 工作流 `08` 纯像素无损 4K 超分 & 工作流 `17` 视频超分
  6. *(真 4K 精修可选)* [`ComfyUI_UltimateSDUpscale`](https://github.com/ssitu/ComfyUI_UltimateSDUpscale) — 工作流 `09` / `10` MOSS 1.1 精准 8 分块 4K 精修
  7. *(MiniMax H3 视频必备)* [`ComfyUI-ClipProj`](https://github.com/nicolab28/ComfyUI-ClipProj) (`>= 0.1.13`) — 工作流 `11`–`13` / `15` 用 4B CLIP 替代 32B 的核心投影节点
  8. *(1080p 极速电商换脸可选)* [`ComfyUI-HyperSwap-Lite`](custom_nodes/ComfyUI-HyperSwap-Lite/) — 已内置本仓库，复制到 `ComfyUI/custom_nodes/` 即可运行工作流 `16`

### 2. 基础模型清单

| 类型 | 放置目录 | 推荐文件名 | 用途 |
| :--- | :--- | :--- | :--- |
| **主底模 (极速主力)** | `models/diffusion_models/` | `krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors` (7.50 GB) | 8GB 显存 95s 极速主力，清透日系首选（HF: `nukomasshigura/Krea2-Cat-Tower`） |
| **主底模 (暗黑哥特)** | `models/diffusion_models/` | `DasiwaKrea2TurboRaw_darkdesireV3TurboUC_int8.safetensors` (12.84 GB) | 暗金/哥特/厚重天鹅绒光影首选（HF: `releaseworthy/dasiwa-krea2-turbo-int8`） |
| **主底模 (官方基准)** | `models/diffusion_models/` | `krea2_turbo_fp8.safetensors` (12.01 GB) | 官方 FP8 基准模型 |
| **文本编码器** | `models/text_encoders/` | `qwen3vl_4b_fp8_scaled.safetensors` | Krea 2 专用（`CLIPLoader` 选 `type=krea2`） |
| **VAE** | `models/vae/` | `qwen_image_vae.safetensors` | Krea 2 专用（严禁与 MOSS 的 `flux2-vae` 混连潜空间） |

> 完整 LoRA 清单与来源详见 [`docs/03_lora_recipes_and_ab_tests.md`](docs/03_lora_recipes_and_ab_tests.md)；MiniMax H3 视频 / ClipProj 4B / HyperSwap ONNX 完整模型清单与下载链接详见 [`docs/07_video_minimax_h3_faceswap_and_upscale.md`](docs/07_video_minimax_h3_faceswap_and_upscale.md)。

### 3. 启动 ComfyUI（8GB VRAM + 16GB RAM 稳妥档）

```bash
python main.py --port 8188 --use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk --cache-none
```

或直接使用 [`scripts/launch_comfyui_8gb_16gb.bat`](scripts/launch_comfyui_8gb_16gb.bat)。

### 4. 导入工作流或使用 CLI 跑图

- **GUI 方式**：将 `workflows/` 下的 `.json` 直接拖进 ComfyUI 网页，或复制到 `ComfyUI/user/default/workflows/` 后在侧边栏打开。
- **CLI 方式**：

```bash
# 检查本地 ComfyUI 服务状态与剩余显存
python scripts/run_krea2.py --check

# 使用 Hybrid+Polish + Cat Tower INT4 跑图（支持环境变量 COMFYUI_URL / COMFYUI_OUTPUT_DIR）
python scripts/run_krea2.py --recipe hybridPolish --prompt-file my_prompt.txt --prefix Krea2/my_shot
```

---

## 按场景选择工作流与文档

- **第一次配 8GB 显卡环境 / 总是 OOM 闪退** → 先看 [`docs/01_hardware_and_vram_8gb.md`](docs/01_hardware_and_vram_8gb.md)
- **嫌 FP8 跑图太慢（4 分钟一张）想压缩到 95 秒** → 看 [`docs/02_speed_and_models_benchmark.md`](docs/02_speed_and_models_benchmark.md) + 用工作流 `01`
- **选 LoRA 权重、总把画面烘糊 / 变油腻 2.5D** → 看 [`docs/03_lora_recipes_and_ab_tests.md`](docs/03_lora_recipes_and_ab_tests.md)
- **想做单人锁脸、4 人同框、无冲突换装、修手** → 看 [`docs/04_reference_multichar_swap_inpaint.md`](docs/04_reference_multichar_swap_inpaint.md) + 用工作流 `01` / `02` / `03`
- **Krea 2 出图总是发灰平淡、楼梯穿帮、镜头不炸** → 看 [`docs/05_prompt_engineering_cfg1.md`](docs/05_prompt_engineering_cfg1.md)
- **定稿后想无损拉到真 4K，或给 1K/2K 老图 87 秒洗质感** → 看 [`docs/06_4k_upscale_seedvr2_and_moss.md`](docs/06_4k_upscale_seedvr2_and_moss.md) + 用工作流 `08`（SeedVR2 纯像素）/ `09`（MOSS 精修）/ `10`（端到端）
- **想在 8GB 显卡上跑 MiniMax H3 音画同步视频（T2V/I2V）、视频换装、38 秒 1080p 电商换脸或视频超分** → 看 [`docs/07_video_minimax_h3_faceswap_and_upscale.md`](docs/07_video_minimax_h3_faceswap_and_upscale.md) + 用工作流 `11`–`17`

---

## 致谢与版权声明（Credits & License）

本工作流能够成立，离不开开源社区各位底模、LoRA 与 ComfyUI 插件作者的无私贡献，在此特别署名致谢（请前往原作者页面获取权重，**本仓库严禁也不包含任何 `.safetensors` 权重文件**）：

- **开源底模**：
  - Krea 2 官方模型体系（`krea/Krea-2-Turbo`）
  - **Cat Tower Turbo INT4 ConvRot** — `nukomasshigura`（[Hugging Face](https://huggingface.co/nukomasshigura/Krea2-Cat-Tower)）
  - **DaSiWa Krea 2 Turbo V3 INT8** — `releaseworthy` / DaSiWa（[Hugging Face](https://huggingface.co/releaseworthy/dasiwa-krea2-turbo-int8)）
  - **MiniMax H3 视频模型与 Turbo LoRA** — MiniMax / Comfy-Org（[`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3)）、LightX2V（[`lightx2v/Minimax-h3-Turbo`](https://huggingface.co/lightx2v/Minimax-h3-Turbo)）及 W4A8 ConvRot 社区量化作者（[`Winnougan`](https://huggingface.co/Winnougan/MiniMax-H3-INT4_Convrot_ComfyUI) / [`koongrizzly`](https://huggingface.co/koongrizzly/MiniMax_H3_int4_W4A8_ConvRot_Pruned)）
  - **ClipProj 4B→32B 投影矩阵** — `NicoLab28`（[`NicoLab28/ClipProj-MiniMax-H3`](https://huggingface.co/NicoLab28/ClipProj-MiniMax-H3)）
  - **HyperSwap 256 & ONNX 人脸生态** — FaceFusion（[`facefusion/models-3.3.0`](https://huggingface.co/facefusion/models-3.3.0)）
- **开源 LoRA 创作者**（完整参数表与直达链接见 [`docs/03_lora_recipes_and_ab_tests.md`](docs/03_lora_recipes_and_ab_tests.md)）：
  - `极光旧梦 v1.1 (auroraNostalgia)` — **`qingjiubenqing`**（[Civitai #3001800](https://civitai.com/models/3001800)）
  - `Afterlight_v1` & `Detailer-KREA2` — **`alcaitiff`**（[Civitai #2776767](https://civitai.com/models/2776767) / [Civitai #2729908](https://civitai.com/models/2729908)）
  - `KR2_NeoObscura_10` — **`NeuralVandal`**（[Civitai #2861285](https://civitai.com/models/2861285)）
  - [`wlop_c1`](https://www.modelscope.cn/models/shijingyuan0186/wlop) & [`Krea2Rella_c1`](https://www.modelscope.cn/models/shijingyuan0186/Krea2Rella)（**`shijingyuan0186`**）、[`light_c1`](https://www.modelscope.cn/models/bakaff/light)（**`bakaff`**）、[`krea2-midj_c1`](https://www.modelscope.cn/models/fengmu/krea2-midj)（**`fengmu`**）、[`z3zz4-k2-4_c1`](https://www.modelscope.cn/models/storyaura/z3zz4-k2-4)（**`storyaura`**）— ModelScope
  - `krea2-anythng` Sketch ControlNet — **`tori29umai`**（[Hugging Face](https://huggingface.co/tori29umai/krea2-controlnet)）
- **核心自定义节点**：[`kgilper/krea-reference`](https://github.com/kgilper/krea-reference) · [`K3nt3L/ComfyUI-Krea2-Enhancer`](https://github.com/K3nt3L/ComfyUI-Krea2-Enhancer) · [`yolain/ComfyUI-Easy-Use`](https://github.com/yolain/ComfyUI-Easy-Use) · [`tori29umai0123/comfyui-krea2-controlnetPlus`](https://github.com/tori29umai0123/comfyui-krea2-controlnetPlus) · [`numz/ComfyUI-SeedVR2_VideoUpscaler`](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) · [`ssitu/ComfyUI_UltimateSDUpscale`](https://github.com/ssitu/ComfyUI_UltimateSDUpscale) · [`nicolab28/ComfyUI-ClipProj`](https://github.com/nicolab28/ComfyUI-ClipProj)

### 协议与版权边界
- 本项目原创文档、工作流 JSON、脚本与 SVG 示意卡采用 **MIT License** 开源。
- 仓库内所有展示图与角色参考卡均为作者原创；任何曾用于本地对比测试的第三方参考图均因版权保护意识已主动移除并以 SVG 示意卡占位。如涉及任何版权疑虑，欢迎提 Issue 联系，我们将第一时间处理。
