# 05｜Krea 2 (`cfg=1.0`) 美术导演级长提示词工程指南

Krea 2 使用 `Qwen3-VL` 作为文本编码器，且在蒸馏 Turbo 模式下全程运行于 **`cfg = 1.0`（无负向提示词 CFG 推力）**。这导致传统 SDXL / NovelAI 的短标签与负向堆砌写法在 Krea 2 上完全失效，甚至会引发严重的「发灰、变平、构图缩水」问题。

---

## 1. 最致命的 `cfg=1.0` 反直觉陷阱：远离“克制类”词汇

在 `cfg=1.0` 下，正向提示词里塞入以下词汇会直接杀死画面张力与光影反差：
- ❌ `restrained`, `soft`, `subtle`, `smooth matte`, `minimalist gentle lighting`
- ❌ 大段 `NEVER / ZERO / NO ...` 负向禁忌词墙（不仅无法当负向生效，反而把模型注意力全吸引到你不想要的东西上！）

### 正确做法：全部改写为**高张力的正向视觉动词与电影镜头语言**

| 容易翻车的平庸写法 | 高胜率美术导演写法 |
| :--- | :--- |
| `anime girl standing in a building, soft lighting` | `extreme elevated 16mm wide-angle plunging bird's-eye perspective, LARGE and commanding foreground figure dominating the left third, crisp deep cool slate shadows contrasting against blinding pure glacial-white skylight` |
| `nice color, no messy colors` | `strict limited color palette: ~65% glacial white and optically clear glass, ~22% ice-blue ambient shadow, ~5% crisp slate-graphite ink shadow, and ~8% vivid crimson as the SOLE warm focal accent` |
| `good composition, clean background` | `generous clean negative space (at least 35% of the frame), silent narrative storytelling with the character gazing down into the architectural abyss rather than staring stiffly at the camera` |

---

## 2. 用“正向物理描述”根治 3D 建筑与人体穿帮

Krea 2 画大场景极强，但如果不写明真实世界的几何锚点，很容易画出“埃舍尔双向阶梯”、悬浮鞋跟或断掉的手臂。

### 建筑与楼梯物理锚定模板
- **锚定顶部平台**：明确写出后脚后方有一块**平坦、实心的顶层露台/平台**（`unambiguous flat solid top terrace landing behind the rear foot`），彻底堵死楼梯同时向两个方向下坠的悖论。
- **锁定唯一旋转方向与步数密度**：写清单一走向（例如 `strictly clockwise downward`）和**厚实分明的阶梯密度**（`chunky distinct steps, ~16–20 per turn`），避免画出细密的手风琴百叶窗锯齿。
- **标明层高净空**：强调 `a full-story vertical drop below the top rim with clear vertical air gap between turns`。

### 站姿接地与玻璃材质避坑
- **防止高跟鞋悬空打滑**：明确写出前脚鞋底**平实、稳固地踩在远离倒角边缘的水平顶面上**，并带有一小块自然的接触阴影（`planted flat and square on the horizontal top face away from the bevel edge with a crisp natural contact shadow`）。
- **防止透明玻璃被涂满红漆**：不要在透明玻璃/冰面附近写“鲜红的倒影”（Krea 2 会直接在玻璃内部糊一大片红漆条纹），改写为 `optically clear glass with subtle cool sky refraction`。

### 双手完整收口
- 无论角色做什么动作，都在段落中**显式交代左右双臂与两只五指手的去向与动作**（例如一只手扶剑柄/托盘，另一只手自然垂落或轻扶栏杆），大幅降低断手与六指概率。

---

## 3. 黄金 6 段式长提示词结构

使用下方 6 段结构编写长提示词（配合 `Hybrid+Polish` 或 `Plan C`），成片率与空间戏剧张力最稳定：

```text
[1. 画幅、风格与镜头语法]
  画质定位（剧场版 2D 动漫主视觉 / 超现实海报）+ 镜头焦段与机位（16mm 俯拍 / 低机位仰拍 / 强烈近大远小透视）+ 核心主题。

[2. 空间几何、前景比例与建筑物理]
  主体占画面的比例与站位区域 + 明确前景/中景/远景纵深 + 35% 以上留白区域。

[3. 核心建筑或场景道具细节]
  单一连贯的主体建筑形态、物理材质（抛光大理石、铸金栏杆、通透玻璃）与光学折射表现。

[4. 角色身份、接地姿态、完整解剖与叙事眼神]
  若使用 V11 参考图，明确写明 `from Input 1`（或 `Input 1..4` 分区绑定）+ 精确复核后的发色/瞳色 + 双脚接地姿态 + 双臂双五指动作 + 非呆板直视镜头的叙事视线。

[5. 发型动态、布料剪裁与配饰]
  发丝与丝带的受力飘动方向 + 服装结构材质细节（避免自相矛盾的配件描述）。

[6. 严格色比、高反差光影与极简收尾]
  3~4 种主色调百分比分配 + 强烈冷暖/明暗光影关系 + 末尾用一句极简正向质感约束收口（不要写长篇负向墙）。
```

---

## 4. `w10p,` 触发词自动管理提醒

- 凡是包含 `wlop_c1-st4000.safetensors` 的单遍或 Pass 1，需要在提示词最前面加上 `w10p, `；
- `Plan C` / `Plan A` 的 **Pass 2** 只挂载 `极光旧梦 v1.1`（不含 `wlop`），此时 Pass 2 编码器**不要带 `w10p,`**。
- 使用本仓库的 [`scripts/run_krea2.py`](../scripts/run_krea2.py) 时，脚本会自动检测每个 Pass 是否包含 `wlop` 并自动补齐或剥离 `w10p,`，无需手动维护两份提示词。
