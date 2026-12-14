# 02｜250 秒 → 95 秒提速方案与底模实测横评

在 RTX 4060 (8GB VRAM) 上，官方 `krea2_turbo_fp8.safetensors` (`12.01 GB`) 因为超出 8GB 显存，每一步都需要频繁在显存与系统内存之间搬运权重，导致 12 步生图耗时高达 **245~250 秒**。

经过系统的底模与采样器 A/B 实测，我们将单图耗时压低到 **95 秒（2.63× 加速）**，且画质不仅无损，反而在亮部清晰度与线条锐度上更胜一筹。

---

## 1. 提速核心配方（两步叠满 2.63× 加速）

### 加速一：换用 `Cat Tower Turbo INT4 ConvRot`（提速 1.75×）

- **文件**：`krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors`（**7.50 GB**）
- **来源**：Hugging Face `nukomasshigura/Krea2-Cat-Tower`
- **原理**：7.50 GB 体积几乎完整驻留 8GB 显存，配合 ComfyUI `0.46.0+` 的 `comfy_kitchen` CUDA INT4 核函数与 `--use-ck-attention`，大幅减少 PCIe 权重卸载往返。
- **实测（12 步 `er_sde / simple`, `1088×1440`, 挂满 7 个 LoRA）**：从 FP8 的 `245~250s` 降至 **`140.1s`**，INT4 量化几乎无糊边，阳光/羽翼/建筑锐度表现极佳。

### 加速二：启用官方 Turbo 连续 Sigma 曲线（再提速 1.47× → 总计 2.63×）

- **插件**：[`ComfyUI-Krea2-Enhancer`](https://github.com/K3nt3L/ComfyUI-Krea2-Enhancer)
- **核心节点链路**：
  ```text
  Krea2TurboReferenceSigmaSchedulerFromLatent (mu=1.15, steps=8)
    + BasicGuider (cfg=1.0 语义等效，无负向拖累)
    + KSamplerSelect (er_sde)
    + RandomNoise
    -> SamplerCustomAdvanced
  ```
- **为什么比普通 `KSampler (simple)` 快且稳？**
  普通 `simple` 调度器并不是针对 Krea 2 Turbo 蒸馏轨迹校准的，往往需要 12 步才能收敛。换成 `Krea2TurboReferenceSigmaSchedulerFromLatent` (`mu=1.15`) 搭配 `er_sde` 后：
  - **8 步主力档**：**`95.2 秒`**（`Cat Tower INT4` + 7 LoRA + V11 参考图），质量追平甚至略胜 12 步 `simple`（羽毛、丝绸反光更干净）；
  - **6 步极速抽卡档**：**`75.1 秒`**，保有约 95% 成品质量（仅极细金属花丝略微柔和），非常适合快速挑种子与测试构图。

---

## 2. 三大主力底模实测对比（RTX 4060 8GB）

> **重要避坑发现（关于微调底模）**：
> 切勿裸跑（0 LoRA）微调底模！实测 `DaSiWa V3` 裸跑出图发平偏弱；**但只要叠上我们的 `Hybrid+Polish` 7-LoRA 配方，微调底模的色彩底蕴与速度优势会瞬间拉满。**

| 底模文件 | 精度 / 体积 | 12 步 `simple` 耗时 | 8 步 `Turbo Sigma` 耗时 | 画面风格定位与适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors`** | INT4 ConvRot (`7.50 GB`) | `~140s` | **`~95s`**（6 步 `~75s`） | **8GB 显存日常主力首选**。清透通透、线条利落、天空/教堂/现代场景锐度最高 |
| **`DasiwaKrea2TurboRaw_darkdesireV3TurboUC_int8.safetensors`** | INT8 ConvRot (`12.84 GB`) | `~210s` | `~145s` | **暗黑 / 哥特 / 暗金天鹅绒首选**（HF: `releaseworthy/dasiwa-krea2-turbo-int8`）。暗部层次与王座/羽翼对称度优于官方 FP8，且比 FP8 快 ~16% |
| **`krea2_turbo_fp8.safetensors`** | FP8 (`12.01 GB`) | `~245–250s` | `~170s` | **官方基准线**。配合 `Plan C` 两遍流程或特殊风格 LoRA（如 `NeoObscura 1.15`）作为标准参考 |

---

## 3. 零开销细节增益节点：`Krea2T-Enhancer-Advanced`

来自 `ComfyUI-Krea2-Enhancer`：
- **推荐参数**：`strength = 1.15`, `text_scale = 1.10`（插在 LoRA 链末端、进 `BasicGuider` 之前）。
- **实测结论**：几乎 **0 秒额外耗时**，不改变画风，被动提供约 ~5% 的提示词遵循度与五官/饰品精度微调。
- **互斥提醒**：如果已经安装了 `comfyui-krea2-conditioning` (`ConditioningKrea2Rebalance`)，**不要同时满权重叠加**在 `Krea2T-Enhancer-Advanced` 上，两者会对深层特征产生冗余增益导致画面过锐。
