# 04｜参考图锁脸、4 人同框、头身解耦换装与无痕局部重绘

在实测了多款 Krea 2 参考图生态插件后，[`kgilper/krea-reference`](https://github.com/kgilper/krea-reference) **V11** 是目前二次元角色一致性、多人同框与无冲突换装的唯一胜出方案——无需额外权重文件，原生利用 `Qwen3-VL` 在单次编码中同时理解多达 12 张参考卡（在提示词中以 `Input 1`, `Input 2`... 显式索引）。

---

## 1. 单人参考图黄金范式：`1B` 双卡模式

- **核心节点**：`KGKrea2ImageGuideCardV11` → `KGTextEncodeKreaImageReferencesV11`
- **双卡配比**：
  - **Card 1（角色主体）**：`keep the same subject` / 强度 **`0.90–1.00`** / `Subject copying = "preserve same subject"`
  - **Card 2（可选画风卡）**：无文字干净插画 / `suggest the visual style` / 强度 **`0.80–0.90`** / `Subject copying = "avoid copying subject"`
- **编码器关键设置**：
  - `Image detail level = "high - more exact (512)"`
  - `Balance strong cards = "off - use my values"`
- **避坑警告（来自 `1A` 失败测试）**：在没有画风卡平衡的情况下，**切勿把单张角色卡强行推到 `≥ 1.2`**，否则极易触发多手臂、多手指等解剖畸变。
- **对应工作流**：[`workflows/01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json`](../workflows/01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json)

---

## 2. 多人同框零串色：`1B-Multi`（4 角色 6 卡防过烘单 Pass）

V11 原生支持单次编码多张独立卡，但直接塞原图很容易出现「发色互染」「五官串脸」「6 卡权重被自动压扁」和「两遍烘焙变脏」四个坑。

### 经过 A/B 验证的 4 条防串色铁律

1. **参考图预处理（白底化）**：
   Card 1 ~ Card 4 每张角色图**务必先去背景放到纯白底上**，清除杂乱背景、旁边的雕像/道具或其他无关人物；每张角色卡均设为 `keep the same subject`, 强度 **`0.90`**, `preserve same subject`。不同站位尽量错开发色与剪影轮廓。
2. **可选构图与画风卡**：
   - Card 5（构图机位）：`copy the camera framing`（灰阶模糊），强度 **`0.55`**，`avoid copying subject`，`When this card guides = "early layout only"`；
   - Card 6（整体画风）：`suggest the visual style`，强度 **`0.78`**，`avoid copying subject`。
3. **编码器两项生死开关**：
   - **`Balance strong cards` 必须设为 `"off - use my values"`**！默认的 `gentle` 总预算（2.5）会把 5~6 张卡强行压扁到 `~0.35×`，导致全员丢脸！
   - `Written prompt strength = 1.15`，提示词中必须**逐一绑定 `Input 1` / `Input 2` / `Input 3` / `Input 4` 到明确的 3D 空间区域**（例如前景左、中景沙发、右上、右下），且**严禁把文本里的发色/衣色写错**——在 `1.15` 文本强度下，哪怕只写错一个颜色词，模型都会强行把参考卡角色的头发或外套染成文字描述的颜色！
4. **防过度烘焙铁律（亮色场景止步 Pass 1）**：
   亮色粉彩 / 日常阳光多人场景在 `1920×1088` **单 Pass 出图即终稿**！A/B 实测表明，对 6 卡 V11 结果再跑任何 Krea 2 Pass 2（哪怕 `denoise=0.25`）都会导致线条加粗、暗部发脏。如需更大分辨率，请改用纯像素超分（`RealESRGAN` / `SeedVR2`）。
- **对应工作流**：[`workflows/03_多人同框_1B_Multi_4角色6卡_防过烘单Pass.json`](../workflows/03_多人同框_1B_Multi_4角色6卡_防过烘单Pass.json)

---

## 3. 零冲突换装：`1B-Swap`（头身解耦 4 卡）

### 为什么直接塞两张全身图一定会失败？

如果把「目标角色全身图」和「目标服装全身图」直接作为两张卡塞进 V11，模型会产生严重的语义冲突：角色卡的旧衣服会和服装卡打架，而服装卡的原模特脸会反向污染目标角色的五官。

### 解耦核心：把两张参考图裁成「视觉上互不相交的区域」

| 卡片 | 输入图片处理方式 | 模式与核心参数 | 职责 |
| :--- | :--- | :--- | :--- |
| **Card 1 (身份)** | 目标角色的**头部 + 发型特写**（下巴以下的旧衣/手臂/道具全部涂纯白！） | `keep the same subject` / **`1.00`** / `preserve same subject` | 100% 锁定五官、发色、发型与头饰 |
| **Card 2 (服装)** | 换装参考图的**颈部以下裁剪图**（彻底裁掉原图头部与发丝！） | `keep the same subject` / **`0.72`** / `allow subject if useful` | 锁定服装剪裁、材质、姿势与座椅/道具 |
| **Card 3 (机位)** | 完整换装参考图 | `copy the camera framing` / **`0.62`** / `avoid copying subject` / `early layout only` | 仅在去噪初期锁定镜头比例与机位 |
| **Card 4 (光影)** | 完整换装参考图 | `suggest the visual style` / **`0.80`** / `avoid copying subject` | 继承原图打光氛围与色彩基调 |

- **竖版海报推荐分辨率**：`1088×1792`（如需 `Plan C` 两遍可放大至 `1344×2240`）。
- **对应工作流**：[`workflows/02_零冲突换装_1B_Swap_头身解耦4卡.json`](../workflows/02_零冲突换装_1B_Swap_头身解耦4卡.json)

---

## 4. 打破立绘束缚：`NeoObscura 1.15` 低布局锁参数

当把一张白底二次元站姿立绘送进 `KR2_NeoObscura_10 (1.15)` 时，如果沿用默认 V11 权重，白底立绘会把画面强行拉回平庸的动漫站姿。必须把 V11 卡片拆解成**仅保留面部特征、释放构图与画风**：

- `How strongly = 0.72`
- `Early layout guidance = 0.15`
- `Overall style reach = 0.25`
- `Structure layers pull = 0.40`
- `Written prompt strength = 1.25`
- **对应工作流**：[`workflows/04_超现实厚涂海报_NeoObscura_115_低布局锁.json`](../workflows/04_超现实厚涂海报_NeoObscura_115_低布局锁.json)

---

## 5. 手绘草图 / 轮廓构图控制（可选）

使用 [`comfyui-krea2-controlnetPlus`](https://github.com/tori29umai0123/comfyui-krea2-controlnetPlus) + `krea2-anythng_step_007000.safetensors`：
- `Krea2ControlPlusLoRALoader`：`strength = 0.85`, `start_percent = 0.0`, `end_percent = 0.65`（后 35% 释放给画师 LoRA 自由发挥光影细节）；
- `Krea2ControlPlusImageEncode`：`channel_mode = "rgb"`, `normalize = "none"`, 匹配目标潜空间尺寸；
- `Krea2ControlPlusApply` 接入条件链。

---

## 6. 全画布无痕局部重绘（修手 & 消除背景“角落幽灵”）

### 已知 V11 副作用：背景“角落幽灵”
当你把一张包含其他人物的参考图用作 `copy the camera framing` 或 `suggest the visual style` 时，即使选了 `avoid copying subject`，Krea 2 偶尔仍会在画面极左/左上角落的散景中“挤”出一个模糊的半透明人影残影。

### 零接缝修复黄金法则（切忌盲裁放大重绘！）
在 Krea 2 中，**千万不要把一只手或一块角落单独裁出来放大去重绘**——缺少全画布比例上下文会让 Krea 2 把目标物体膨胀塞满整个遮罩框。

**正确操作流程**：
1. 在**原始完整分辨率画布**（如 `2304×1304` 或 `1344×2240`）上，精准绘制贴合目标区域的羽化遮罩（高斯模糊 `10–12px`）；
2. 使用原生节点链：`SetLatentNoiseMask` + `DifferentialDiffusion`；
3. 模型使用单挂 `极光旧梦` (`0.72–0.80`)，`euler / simple`, 12 步：
   - **修手 / 修饰品细节**：`denoise = 0.65–0.75`；
   - **彻底抹除背景角落幽灵并补全干净建筑/散景**：`denoise = 0.90–0.92`；
4. 解码后用 `ImageCompositeMasked` **仅将遮罩区域贴回未经压缩的原图 PNG**，保证画面其余 95% 像素 100% 无损零画质衰退。
