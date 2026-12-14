# 实战样张对照集：参考图 + 完整提示词 → 成图

本页完整公开 7 组 RTX 4060 (8GB VRAM) 本地实测案例的 **输入参考卡**、**参数配置**、**完整可复现提示词** 与 **最终成图**。

- 所有原创参考卡与 SVG 示意占位卡位于 [`examples/references/`](./references/)（WebP 参考卡可直接拖进 ComfyUI `LoadImage` 使用）
- 所有完整提示词位于 [`examples/prompts/`](./prompts/)（UTF-8 `.txt`，可直接配合 `scripts/run_krea2.py --prompt-file` 或粘贴到工作流编码器中）
- **版权声明**：本页展示的所有角色参考卡与成图均为作者原创素材；对于测试阶段曾临时参考过的第三方画师构图/服装图，出于对原作者版权的严格尊重与防侵权意识，**已全部主动移除并用原创 SVG 参数示意卡占位替代**。请使用者在本地测试时同样只使用自己的原创素材或已获授权的图片。

---

<a id="case-1"></a>

## 案例 1｜⚡ 95 秒极速主力：`Cat Tower INT4` + `Hybrid+Polish` (8 步)

- **工作流**：[`01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json`](../workflows/01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json)
- **配置**：`Cat Tower INT4` (`7.50 GB`) + `Hybrid+Polish` (7 LoRA) + `Krea2T-Enhancer-Advanced` + `Turbo Sigma (mu=1.15)` + `er_sde` **8 步** (`1088×1440`)，实测耗时 **`95.2 秒`**
- **V11 参考卡**：Card 1 (`keep the same subject`, `0.95`, `preserve same subject`)

| 输入参考图 (`Input 1`) | 最终成图（8 步 / 95.2s） |
| :---: | :---: |
| <img src="./references/01_angel_char.webp" height="440" /> | <img src="../assets/01_cattower_int4_95s_8step_angel.webp" height="440" /> |

<details>
<summary>📄 展开完整提示词（<a href="./prompts/01_angel_95s_cattower_int4.txt">01_angel_95s_cattower_int4.txt</a>）</summary>

```text
w10p, Exquisite theatrical 2D anime key visual illustration of the divine pale-blonde seraphim goddess from Input 1, retaining her exact serene refined anime face with clear luminous golden eyes well-lit by soft warm frontal key light, long flowing pale-blonde wavy hair, ornate gold celestial crown and floating golden starburst halo, massive layered white feathered wings with delicate gold filigree accents, high-slit pure white ceremonial gown laced with gold gothic filigree, white gold-trimmed thigh-high stockings and white gold-accented stiletto heels, gripping her colossal ornate gold-and-crystal greatsword cleanly in her slender five-fingered hand. Dynamic slightly low-angle three-quarter wide shot standing atop a sunlit marble sky-cathedral terrace overlooking drifting golden sunset clouds and distant crumbling ivory arches; radiant golden afternoon sunbeams stream diagonally behind her spread wings creating crisp luminous rim highlights along her hair and feathers while keeping her face crystal clear, delicate, and brightly defined. Razor-sharp clean 2D anime ink linework, refined color harmony, cinematic depth of field, zero blur, anatomically clean hands.
```

</details>

---

<a id="case-2"></a>

## 案例 2｜🦇 暗黑哥特深度：`DaSiWa V3 INT8` + `Hybrid+Polish`

- **工作流**：复用 [`01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json`](../workflows/01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json)，仅将底模切为 `DasiwaKrea2TurboRaw_darkdesireV3TurboUC_int8.safetensors`
- **配置**：`Hybrid+Polish` (7 LoRA) + `Krea2T-Enhancer-Advanced` (`1088×1440`)，比官方 FP8 快 ~16%，暗部丝绒与暗金层次更深邃
- **V11 参考卡**：Card 1 (`keep the same subject`, `0.95`, `preserve same subject`)

| 输入参考图 (`Input 1`) | 最终成图 |
| :---: | :---: |
| <img src="./references/02_succubus_char.webp" height="440" /> | <img src="../assets/02_dasiwa_v3_int8_gothic_throne.webp" height="440" /> |

<details>
<summary>📄 展开完整提示词（<a href="./prompts/02_succubus_dasiwa_v3_gothic.txt">02_succubus_dasiwa_v3_gothic.txt</a>）</summary>

```text
w10p, Exquisite theatrical 2D anime key visual illustration of the alluring dark-haired succubus from Input 1, keeping her exact refined anime face with soft rose blush, sultry glowing dark crimson-amber eyes, long wavy charcoal-black hair, curved black demon horns with crimson-red tips and delicate antique-gold filigree tiara, spread black bat wings with translucent deep crimson membranes and tiny hanging gold chains, and slender black spade-tipped demon tail with gold clasp. She wears her exact glossy black gothic corset dress laced with gold filigree and layered black-and-crimson ruffled train, sheer dark thigh-high stockings with garter straps, and glossy black-and-gold pointed stiletto heels with delicate gold ankle chains. She reclines regally with crossed legs upon an ornate carved black-obsidian and deep crimson velvet gothic throne (completely replacing any stone statue from Input 1), gracefully raising an ornate filigree crystal chalice filled with glowing ruby wine in her slender five-fingered right hand while her left hand rests lightly on the carved obsidian armrest. Dramatic slightly low-angle wide editorial framing inside a towering ruined moonlit cathedral; a colossal blood-red rose stained-glass window blazes behind her as cool silver moonlight and warm floating golden candle embers illuminate her face, silk ruffles, and metallic gold trim with razor-sharp rim highlights. Ultra-crisp 2D anime ink linework, deep cinematic contrast, zero blur, anatomically clean five-fingered hands.
```

</details>

---

<a id="case-3"></a>

## 案例 3｜🃏 暗金逆光两遍：`1B` 双卡 + `Plan C` (`1440×1920`)

- **配方**：Pass 1 `Hybrid Mix` (`1088×1440`) + V11 双卡 → Lanczos → Pass 2 单挂 `极光旧梦 v1.1 (0.85)` (`1440×1920`, `denoise=0.40`, 不带 `w10p,`)
- **V11 双卡**：Card 1 角色 (`keep the same subject`, `0.95`) + Card 2 画风 (`suggest the visual style`, `0.85`, `avoid copying subject`)

| Card 1 角色参考 (`Input 1`) | Card 2 风格参考 (`Input 2`) | 最终成图 (`Plan C` 两遍) |
| :---: | :---: | :---: |
| <img src="./references/02_succubus_char.webp" height="360" /> | <img src="./references/03_tarot_style.webp" height="360" /> | <img src="../assets/03_planC_1B_dualcard_tarot.webp" height="360" /> |

<details>
<summary>📄 展开完整提示词（<a href="./prompts/03_succubus_planC_tarot.txt">03_succubus_planC_tarot.txt</a>）</summary>

```text
w10p, Create a breathtaking 3:4 vertical luxury dark-baroque anime tarot card key visual blending razor-fine antique gold-foil Art Nouveau occult framing with overwhelming extreme wide-angle 16mm foreshortening and seductive nocturnal allure.

Iconic dark-gold celestial tarot frame and spatial depth:
Frame the entire 3:4 vertical composition with an ultra-intricate, museum-grade antique champagne-gold filigree occult tarot card border etched against a bottomless velvety pitch-black cosmic void speckled with fine shimmering golden stardust: delicate symmetrical Art Nouveau thorns, celestial corner sun-and-moon medallions at the upper corners, and an ornate crescent-and-eight-point-star emblem anchoring the bottom center. Directly behind the demoness's head, radiate a majestic concentric golden astronomical astrolabe halo bursting with fine golden rays, delicate geometric rings, and luminous starlight spikes that crown her curved horns. Let subtle translucent tendrils of liquid gold smoke and crimson-lit embers curl gracefully around her silhouette, with her hands and dark bat wingtips breaking slightly forward across the ornate gold border for breathtaking 3D pop-out depth.

Extreme wide-angle reaching pose, flawless hands, and seductive gaze:
Capture the alluring demoness anime woman from an intense, hypnotic ultra-wide-angle close frontal perspective as she leans forward out of the dark starry frame, reaching BOTH slender pale porcelain hands dramatically straight toward the camera lens in bold perspective foreshortening as if beckoning and drawing the viewer into her embrace. Render BOTH enlarged foreground hands with 100% anatomical perfection: open palms facing toward the viewer with exactly five slender, naturally proportioned tapered fingers on each hand, glossy dark obsidian-crimson manicured nails, soft luminous champagne-gold rim lighting along her knuckles and delicate palms, and subtle translucent warm skin tones.
Tilt her head slightly with an intoxicating, languid half-lidded gaze looking straight into the viewer's eyes: luminous warm golden-crimson eyes beneath wispy dark bangs, delicate rosy blush across pale porcelain cheeks, slightly parted lips in a soft enigmatic smile, and exquisite intricate golden drop earrings and thorny gold choker.

Exact 003-succubus identity and crimson-black baroque richness:
Preserve her unmistakable signature identity: voluminous flowing wavy obsidian-black hair cascading around her shoulders, large sculpted ribbed obsidian-to-crimson curved devil horns intertwined with a delicate thorny golden spire crown, grand crimson-membrane bat wings accented with fine dangling golden chains unfurling majestically behind her shoulders into the starry dark void, and an ultra-refined form-fitting black-and-deep-crimson gothic corset gown laced with fine antique-gold thorn filigree, shimmering dark satin, and delicate sheer black-and-crimson drapery.

Disciplined obsidian + antique gold + subtle crimson palette and luminous finish:
Enforce decadent museum-grade dark-luxury color harmony: fifty-six percent velvety obsidian pitch-black cosmic void, lustrous jet-black hair, and deep shadow richness; twenty-four percent radiant antique champagne-gold, burnished filigree linework, glowing celestial halo rays, and fine drifting golden stardust; twelve percent luminous translucent porcelain skin with delicate rosy blush and warm golden rim highlights; and eight percent deep ruby-crimson accenting her curved horn tips, glowing bat-wing membranes, subtle gown trim, and deep-crimson eye luster. Render as an ultra-refined two-dimensional cinematic anime illustration with razor-sharp filigree ink linework, luminous translucent skin rendering, breathtaking depth of field between her reaching foreground fingertips and glowing golden halo, and opulent collectible tarot card polish. Strictly exclude: marble statues, white background, text or letters, extra fingers, six fingers, four fingers, mutated palms, stiff flat pose, muddy brown shadows, neon cyan/green/purple clutter, or plastic 3D CGI skin.
```

</details>

---

<a id="case-4"></a>

## 案例 4｜👥 4 角色 6 卡零串色同框：`1B-Multi` 防过烘单 Pass (`1920×1088`)

- **工作流**：[`03_多人同框_1B_Multi_4角色6卡_防过烘单Pass.json`](../workflows/03_多人同框_1B_Multi_4角色6卡_防过烘单Pass.json)
- **核心要点**：4 张角色卡均去背景置纯白底（各 `0.90`），`Balance strong cards = "off - use my values"`，`Written prompt strength = 1.15`，亮色场景**止步 Pass 1** 彻底避免线条变粗和暗部发脏

| Input 1 (左前景) | Input 2 (中后沙发) | Input 3 (右上) | Input 4 (右下) | Input 5/6 (构图占位示意) |
| :---: | :---: | :---: | :---: | :---: |
| <img src="./references/04_multi_c1_heroine.webp" height="210" /> | <img src="./references/04_multi_c2_catgirl.webp" height="210" /> | <img src="./references/04_multi_c3_tomboy.webp" height="210" /> | <img src="./references/04_multi_c4_jk.webp" height="210" /> | <img src="./references/placeholder_multi_card56_layout.svg" height="170" /> |

> *版权保护说明：本仓库严格避免未经授权转载第三方画作，因此原测试用构图参考图已主动移除，改用上方原创 SVG 占位卡说明 4 角色空间分区与 Card 5/6 参数规范；复现时请使用您自己的原创/已授权参考图，或不连 Card 5/6 纯靠提示词构图。*

<p align="center">
  <img src="../assets/04_1B_multi_4char_6card_singlepass.webp" width="840" />
</p>

<details>
<summary>📄 展开完整提示词（<a href="./prompts/04_multi4_livingroom_singlepass.txt">04_multi4_livingroom_singlepass.txt</a>）</summary>

```text
High-angle wide-angle three-quarter overhead anime group key visual illustration of strictly four distinct young women hanging out together inside a bright, sunlit, cozy Japanese manga-circle living room studio, rendered in a delicate luminous modern 2D anime game anniversary CG art style with warm pastel daylight, crisp fine ink lineart, and radiant airy bounce lighting.

Camera and Spatial Architecture: High-angle wide lens looking diagonally down across a sunlit pastel living room filled with lived-in creative charm. Bright warm morning sunlight pours through sheer white floor-to-ceiling curtains at the upper center, illuminating pale cream hardwood floors, a pink-and-white checkered rug, a pale-pink plush sofa on the upper left, and a square low white coffee table at the center-right cluttered with blue-inked manga draft sheets, open sketchbooks, a drawing tablet with detachable black keyboard, pens, ink bottle, pastel pencil case, ruler, pink tissue box, green snack pack, and ceramic tumblers. Along the far-left background corner behind the foreground woman sits only a clean empty cream wall, a slender floor lamp, and white wooden bookshelves with artbooks and a potted plant—zero extra people anywhere in the background.

Four Distinct Characters (strictly four girls total, each preserving her exact individual identity, hair color, eye color, hairstyle, and signature outfit from her reference image without blending):
1. Foreground Left (from Input 1): Large in the left foreground from a three-quarter rear-side angle, the graceful young woman from Input 1 with long wavy chestnut-brown hair, warm amber eyes, and delicate drop earrings, wearing her ivory ruffled collared blouse with dark bow tie and blue gem brooch, and her dark navy gold-embroidered open-sleeve vintage corset dress with gold chain tassel; she carries a rectangular wooden serving tray holding a white plate of fresh strawberry shortcake, pastel macarons, and three porcelain teacups of red tea and latte, turning her head gently over her right shoulder with a warm welcoming smile toward the table.
2. Midground Left Sofa (from Input 2): Sitting comfortably on the pale-pink sofa behind the tray, the lively catgirl from Input 2 with long golden-blonde hair, tall fluffy golden cat ears, her signature pure white cloth headband tied with fluttering white ribbons around her forehead, bright blue-violet eyes, white frayed crop tank top, white arm bandages, dark brown belted shorts with thigh strap, white thigh-high socks, brown lace-up boots, and her fluffy white cat tail curled on the sofa; she leans back with legs tucked up next to a round plush cat cushion, happily reading an open comic book held in both hands.
3. Midground Center-Right (from Input 3): Standing at the far side of the low white coffee table leaning forward energetically, the cool spirited tomboy girl from Input 3 with short tousled ink-black hair with bright silver-white sheen and cool lavender-blue eyes, wearing her all-white oversized techwear hooded jacket with dark charcoal quilted lining and silver star sleeve emblem over a white cropped tank top with silver buckle chest strap and white strapped techwear skirt-shorts (strictly cool monochrome white, silver, and charcoal palette from Input 3); her right hand braces cleanly on the white tabletop beside a blue-inked manga manuscript while her left arm lifts proudly upward holding two finished blue-line manga draft pages with a bright confident grin.
4. Foreground Bottom-Right (from Input 4): Seated on the floor at the bottom-right corner beside the low white coffee table, the cool composed schoolgirl from Input 4 with long ash-silver hair tied in a side ponytail with a pale yellow ribbon and calm pale-gold eyes, wearing her grey knit V-neck sweater vest over a crisp white collared shirt and dark tie, grey pleated skirt, grey socks, black loafers, and dark charcoal-olive hooded windbreaker jacket draped casually off her shoulders; her left hand rests naturally on the tablet keyboard while her right hand holds a slim stylus pen lightly near her lips as she glances calmly up toward the camera.

Lighting and Quality: Bright airy pastel sunlight, luminous backlit rim highlights catching all four distinct hairstyles, natural soft contact shadows beneath every mug, book, and figure, anatomically accurate slender five-fingered hands on all four girls, unified warm sunlit studio atmosphere, museum-grade modern 2D anime key visual finish.
```

</details>

---

<a id="case-5"></a>

## 案例 5｜🎨 超现实厚涂海报：`NeoObscura 1.15` + V11 低布局锁

- **工作流**：[`04_超现实厚涂海报_NeoObscura_115_低布局锁.json`](../workflows/04_超现实厚涂海报_NeoObscura_115_低布局锁.json)
- **核心要点**：单挂 `KR2_NeoObscura_10 (1.15)`（不叠动漫 LoRA），V11 放开布局与画风约束（`How strongly=0.72` / `Early layout=0.15` / `Style reach=0.25` / `Structure=0.40` / `Prompt strength=1.25`），从普通白底动漫立绘直接跳脱成红黑分割厚涂海报

| 输入参考图 (`Input 1`) | 最终成图 (`NeoObscura 1.15`) |
| :---: | :---: |
| <img src="./references/04_multi_c3_tomboy.webp" height="440" /> | <img src="../assets/05_neoobscura_115_poster.webp" height="440" /> |

<details>
<summary>📄 展开完整提示词（<a href="./prompts/05_neoobscura_115_poster.txt">05_neoobscura_115_poster.txt</a>）</summary>

```text
Illustration image :
A vertical commercial surreal expressionist poster composition split violently down the center by a sharp diagonal line of negative space, the left side filled with flat saturated vermilion crimson and the right side with deep abyssal void black. Emerging monumentally from the crimson left side in a dramatic close-up side-profile portrait is the pale-skinned short-haired girl from Input 1, keeping her delicate facial features, smooth pale porcelain-like skin, half-lidded luminous lavender eye, and tousled short ink-black hair. Fine painterly dark cracks trace delicately across her pale cheek and neck as her dark hair and the black quilted hood of her white futuristic techwear collar dissolve seamlessly into the abyssal black right side, transforming into a lush, intricate tangle of obsidian biomechanical cables, glowing violet optics, and neon cyan conduits drifting through deep atmospheric darkness. Soft sculptural painterly shading on her serene face, fine-art editorial poster lighting, subtle dark film grain, extreme contrast, flat crimson color blocking against deep moody shadows, aggressive negative space. Palette: saturated crimson, abyssal black, porcelain white, lavender, neon cyan and violet. Poster, digital art.
```

</details>

---

<a id="case-6"></a>

## 案例 6｜🌙 夜景清透细节：`Cat Tower INT4` + `Hybrid+Polish`

- **工作流**：[`01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json`](../workflows/01_极速95秒_单人参考图_CatTower_INT4_HybridPolish.json)
- **核心要点**：验证 `Cat Tower INT4 (7.50 GB)` 在夜景竹林、细雨光点、丝绸金线刺绣与双五指吹笛手势上的锐度表现

| 输入参考图 (`Input 1`) | 最终成图 |
| :---: | :---: |
| <img src="./references/06_qipao_char.webp" height="440" /> | <img src="../assets/06_cattower_int4_moonlit_flute.webp" height="440" /> |

<details>
<summary>📄 展开完整提示词（<a href="./prompts/06_qipao_moonlit_flute.txt">06_qipao_moonlit_flute.txt</a>）</summary>

```text
w10p, Exquisite theatrical 2D anime key visual illustration of the regal silver-haired maiden from Input 1, keeping her exact refined aristocratic anime face with clear luminous crimson-red eyes softly illuminated by warm lantern key light, long flowing pale silver-lavender hair pinned half-up with her ornate gold-and-jade hairpin with emerald green tassel and matching gold jade drop earrings. She wears her exact deep forest-black high-slit silk qipao embroidered with radiant golden phoenix plumage, lush dark emerald-black feathered shawl draped across her shoulders, flowing sheer starry dark-emerald and deep-violet inner-lined sleeves/train, and royal-purple pointed heels with gold trim and gold ankle bracelet. She stands gracefully in a dramatic slightly low-angle three-quarter full-body pose on the rain-glistening carved dark-wood balcony of a traditional lakeside pavilion, delicately playing her dark ebony horizontal bamboo flute with its hanging navy-and-gold tassel held cleanly to her lips by both slender five-fingered hands. Behind her stretches a vast misty moonlit lotus lake framed by swaying bamboo silhouettes under a luminous silver full moon; warm floating golden paper lanterns and drifting golden embers rise across the night mist, casting crisp golden rim highlights along her silver hair, dark emerald feathers, shimmering gold phoenix embroidery, and wet wooden floorboards. Ultra-crisp 2D anime ink linework, rich deep emerald-black-gold-violet color harmony, cinematic depth of field, zero blur, anatomically clean hands and complete flute.
```

</details>

---

<a id="case-7"></a>

## 案例 7｜👗 头身解耦零冲突换装：`1B-Swap` 4 卡 + `Plan C` (`1344×2240`)

- **工作流**：[`02_零冲突换装_1B_Swap_头身解耦4卡.json`](../workflows/02_零冲突换装_1B_Swap_头身解耦4卡.json)
- **核心秘籍**：彻底消除「旧衣打架」与「换脸/串发色」的秘诀在于裁图解耦：
  - **Card 1 (`1.00`)**：只留目标角色头部与发型，下巴以下旧衣全部涂纯白；
  - **Card 2 (`0.72`)**：只留服装参考图颈部以下，彻底裁掉原图紫发头部；
  - **Card 3 (`0.62`, `early layout only`) + Card 4 (`0.80`, style)**：用完整参考图继承镜头比例与灯光氛围。

| Card 1 仅头部 (原创涂白示例) | Card 2 仅颈下裁剪示意 | Card 3/4 构图光影示意 | 最终成图 (`1B-Swap` 零冲突) |
| :---: | :---: | :---: | :---: |
| <img src="./references/07_swap_c1_head_only.webp" height="310" /> | <img src="./references/placeholder_swap_card2_neckdown.svg" height="310" /> | <img src="./references/placeholder_swap_card34_framing.svg" height="310" /> | <img src="../assets/07_1B_swap_head_body_decoupled.webp" height="310" /> |

> *版权保护说明：因高度重视原作者著作权、避免任何侵权风险，原测试所用的第三方服装参考图已从仓库与提交历史中彻底移除，并用上方两张原创 SVG 占位示意卡直观标注「颈下裁剪线」与「Card 3/4 防抢脸参数」。使用时请放入您自己的原创或已获授权的服装参考图。*

<details>
<summary>📄 展开完整提示词（<a href="./prompts/07_1B_swap_bunny_lounge.txt">07_1B_swap_bunny_lounge.txt</a>）</summary>

```text
Dramatic low-angle vertical 2D anime key visual illustration of the silver-white twin-tailed anime girl from Input 1 wearing the glossy black bunny-girl outfit from Input 2, seated languidly in a luxury tufted brown leather and ornate gold-trimmed vintage armchair inside a glowing upscale neon lounge, matching the dramatic upward low-angle framing of Input 3 and the luminous crisp modern 2D anime lighting and ink rendering style of Input 4.

Character Identity (strictly from Input 1): She retains the exact delicate face, pale porcelain skin, cool composed slightly condescending downward gaze, vivid glowing crimson-ruby eyes with thick dark eyelashes, ruby diamond drop earrings, and long voluminous pure silvery-white twin-tails hair with silky wind-swept bangs from Input 1. A pair of tall sleek glossy black patent-leather bunny ears (one ear elegantly bent near the tip) rises cleanly from the top of her head alongside her signature crimson-and-gold twin-tail ribbon hairpins, while her long cascading silvery-white twin-tails spill dramatically over her shoulders and drape across the brown leather cushions of the armchair.

Bunny-Girl Costume Swap (strictly from Input 2): She wears a form-fitting glossy black sculpted patent-leather strapless bunny corset bodysuit with subtle ribbed contour seams, black side-lacing ties at the waist, and thin black cross-straps over the chest; a crisp white standing shirt collar fastened with a sleek black satin bow tie centered by a glowing crimson-ruby faceted diamond brooch; sleek black fitted elbow/wrist gloves paired with structured white buttoned french cuffs; thin crimson-accented upper-arm garter bands; sheer fine-mesh black fishnet stockings with a glossy black leather thigh garter strap on her upper thigh; and glossy black patent-leather ankle-strap stiletto heels.

Pose and Low-Angle Camera Composition: Captured from a striking low upward perspective looking up past her long crossed fishnet-clad legs dominating the lower foreground. She reclines gracefully back into the deep brown tufted leather armchair with her legs crossed high, her right arm braced casually on the cushion behind her, and her left elbow propped on her raised knee while her black-gloved left hand rests lightly beneath her chin as she gazes coolly down at the viewer with subtle allure and poise.

Lighting, Palette, and Finish: Cinematic high-contrast luxury lounge backlighting — radiant warm crimson-gold chandelier glow and prismatic lens flare spilling from the upper left, cool electric violet and sapphire ambient shadows across the shadowy ballroom interior and ornate mirrors behind her, crisp razor-sharp 2D anime lineart, gleaming white specular highlights on glossy black patent leather and silver-white hair strands, rich depth of field, zero stray artifacts, anatomically clean slender hands and heels.
```

</details>
