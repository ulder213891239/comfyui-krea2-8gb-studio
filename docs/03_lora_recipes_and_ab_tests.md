# 03｜LoRA 配方矩阵、Turbo 低权重法则与实测淘汰清单

所有 Krea 2 画师与质感 LoRA 均为纯 Diffusion 权重，请统一使用 `LoraLoaderModelOnly` 加载（无需连 CLIP），并将 `cfg` 固定为 **`1.0`**。

---

## 1. 核心配方选型矩阵

| 配方代号 | Pass 1 LoRA 组合 | Pass 2 策略 | 适用场景与实测结论 |
| :--- | :--- | :--- | :--- |
| **`Hybrid+Polish`** *(日常主力推荐)* | `极光旧梦 0.55` + `wlop 0.35` + `Krea2Rella 0.35` + `light 0.30` + `z3zz4 0.30` + **`Afterlight_v1 0.35`** + **`Detailer-KREA2 0.30`** | **单 Pass 直出**（`Cat Tower INT4` + Turbo Sigma 8 步 ≈ **95s**） | **A/B 实测最优 2D 剧场版主视觉**：在保持 100% 干净二次元线条的同时，拉满丁达尔光束、羽翼半透明轮廓光、金属高光与精细花丝 |
| **`Plan C`** *(暗金/逆光/霓虹大片)* | `极光旧梦 0.55` + `wlop 0.35` + `Krea2Rella 0.35` + `light 0.30` + `z3zz4 0.30` (`1920×1088`) | Lanczos 放大至 `2304×1304` + **单挂 `极光旧梦 v1.1 (0.80–0.85)`** (`euler / simple`, 8 步, `denoise=0.38–0.40`) | **暗调/逆光/宝石/塔罗牌天花板**：Pass 1 靠混合栈锁死透视、解剖与构图，Pass 2 用纯极光旧梦“上釉”拉出通透高光与空气感（注意 Pass 2 提示词不要带 `w10p,`） |
| **`Plan B` / 单遍混合** *(亮色粉彩/多人同框)* | 同 `Plan C` Pass 1 (`1920×1088`, `er_sde`) | **跳过 Pass 2**（如需 >2K，改用纯像素超分 `RealESRGAN` / `SeedVR2`） | **亮色日系/多人同框铁律**：任何 Krea 2 二次重绘（哪怕 `denoise=0.25`）都会叠加烘焙 V11 增量与 5 LoRA，导致细线变粗、暗部发闷 |
| **`Plan A`** *(极限广角压迫感)* | 经典 5-LoRA (`wlop 0.40` + `light 0.45` + `Krea2Rella 0.40` + `krea2-midj 0.50` + `z3zz4 0.55`) | 单挂 `极光旧梦 v1.1 (0.90)` | 构图张力与冷峻叙事感最强，适合极简高反差架构大场景 |
| **`NeoObscura 1.15`** *(超现实厚涂海报)* | **单挂 `KR2_NeoObscura_10 (1.15)`**（严禁混挂二次元画师 LoRA） | 单 Pass (`1088×1440`, `er_sde`, 10 步) | **美术馆/杂志级超现实表现主义海报**（红黑切割、瓷质感厚涂塑形、机械/阴影消融） |

---

## 2. 两条反直觉的 LoRA 权重铁律（实测避坑）

### 铁律 A：Turbo 底模上的「功能型 LoRA 低权重法则」

在 `krea2_turbo` 蒸馏底模上，许多基于 Raw 底模训练的光影/细节类功能 LoRA 权重会被放大 **`1.3–1.5×`**：
- **`Afterlight_v1.safetensors`**（Civitai `2776767`）：在 Turbo 上绝对不要开到 `≥ 0.75`（会导致人物面部发黑、光斑过曝炸裂）；压到 **`0.30–0.35`** 叠在 `Hybrid Mix` 上则是神器。
- **`Detailer-KREA2.safetensors`**（Civitai `2729908`）：不要开到 `≥ 1.0`（易产生 3D 塑料感）；**`0.25–0.35`** 即可大幅锐化珠宝、锁链与刺绣且完全保留 2D 笔触。

### 铁律 B：`KR2_NeoObscura_10` 必须反其道而行——高权重 `1.1–1.2` + 脱动漫词

- `KR2_NeoObscura_10.safetensors`（Civitai `2861285`, rank 48）由于训练周期很轻（3 epochs, `lr=1e-4`），在 `0.48–0.70` 区间根本无法触发其核心视觉语言。
- **正确用法**：
  1. 单挂权重 **`1.15`**（不叠任何二次元画师 LoRA）；
  2. 提示词带触发词 `Illustration image :`, `Poster`, `digital art`，**彻底删除 `anime ink linework` / `cel-shaded` 等二次元勾线词**，改用 `soft sculptural painterly shading`；
  3. 配合 V11 锁角色时，必须把布局与画风约束放开（详见 [`04_reference_multichar_swap_inpaint.md`](./04_reference_multichar_swap_inpaint.md)）。

### 铁律 C：为什么不要单独满权重跑 `极光旧梦 v1.1`？

- `krea2_auroraNostalgia(极光旧梦)-AURORAL-1.1.safetensors`（Civitai `3001800`）拥有顶级的玻璃光学折射与发光通透感，但实测发现：
  - 单挂 `1.30` 会严重过熟变成油腻 2.5D + 巴洛克碎屑堆砌；
  - 单挂 `0.68` 又会丢失广角镜头张力与明暗对比；
  - **最优解就是 `Plan C` / `Hybrid+Polish`**：在 Pass 1 降到 **`0.55`** 融合结构画师 LoRA，或作为 Pass 2 的 **`0.80–0.85`** 独立釉层。

---

## 3. 完整 LoRA 文件对照表与开源作者致谢

> 本仓库仅记录配方与下载索引，**不重新分发任何 `.safetensors` 模型权重**。请点击对应来源支持各位开源训练者，并遵守其各自许可协议。

| 文件名（放置于 `models/loras/`） | 开源作者 / 实测直达地址 | 角色定位 | 触发词 / 备注 |
| :--- | :--- | :--- | :--- |
| `krea2_auroraNostalgia(极光旧梦)-AURORAL-1.1.safetensors` | **`qingjiubenqing`** · [Civitai #3001800](https://civitai.com/models/3001800) | 光学通透感、发丝与皮肤发光质感 | 无需 `w10p,` |
| `Afterlight_v1.safetensors` | **`alcaitiff`** · [Civitai #2776767](https://civitai.com/models/2776767) | 体积光束、羽毛边缘透光与金属高光 | Turbo 上限 `0.30–0.35` |
| `Detailer-KREA2.safetensors` | **`alcaitiff`** · [Civitai #2729908](https://civitai.com/models/2729908) | 微观花丝、首饰与材质精雕 | Turbo 上限 `0.25–0.35` |
| `KR2_NeoObscura_10.safetensors` | **`NeuralVandal`** · [Civitai #2861285](https://civitai.com/models/2861285) | 超现实表现主义厚涂海报 | 必须单挂 `1.15`，触发词 `Illustration image :, Poster, digital art` |
| `wlop_c1-st4000.safetensors` | **`shijingyuan0186`** · [ModelScope: wlop](https://www.modelscope.cn/models/shijingyuan0186/wlop) | 戏剧化逆光、轮廓张力、飘动发丝与布料动态 | 需在提示词开头加 `w10p,` |
| `Krea2Rella_c1-st8000.safetensors` | **`shijingyuan0186`** · [ModelScope: Krea2Rella](https://www.modelscope.cn/models/shijingyuan0186/Krea2Rella) | 宏大建筑秩序、精致 2D 动漫勾线与色彩和谐度 | — |
| `light_c1-st2000.safetensors` | **`bakaff`** · [ModelScope: light](https://www.modelscope.cn/models/bakaff/light) | 锐利轮廓光、明暗价值分离与光晕 | — |
| `krea2-midj_c1-st3000.safetensors` | **`fengmu`** · [ModelScope: krea2-midj](https://www.modelscope.cn/models/fengmu/krea2-midj) | 杂志感大场景构图景深与比例压迫感 | 仅 `5lora` / `Plan A` 使用 |
| `z3zz4-k2-4_c1-st5000.safetensors` | **`storyaura`** · [ModelScope: z3zz4-k2-4](https://www.modelscope.cn/models/storyaura/z3zz4-k2-4) | 锐利动漫人物造型与干脆利落的明暗交界线 | — |
| `krea2-anythng_step_007000.safetensors` | **`tori29umai`** · [Hugging Face](https://huggingface.co/tori29umai/krea2-controlnet) | 配合 `controlnetPlus` 实现手绘草图构图控制 | 搭配 `comfyui-krea2-controlnetPlus` |

---

## 4. 实测淘汰 / 不推荐默认使用的方案

| 方案 / LoRA | 淘汰原因（基于二次元高质量插画实测） |
| :--- | :--- |
| `comfyui-krea2edit` + `krea2_identity_edit_v2_r64` | 偏写实拼贴感，人物脸部像强行 P 上去的，与 2D 动漫插画画风割裂 |
| `ostris/krea2_turbo_style_reference` | 风格控制精度与构图稳定性不如 `krea-reference` V11 双卡体系 |
| `MOSS Edit` 用于大幅度换姿势/换大场景 | 适合原图局部微调；大幅度重构镜头会导致构图发平、细节漂移（应直接用 Krea 2 `denoise=1.0` + V11） |
