---
name: comfyui-krea2-studio
description: >-
  Operate a local 8GB-VRAM ComfyUI studio for both 2D anime key visuals (Krea 2 Cat Tower INT4 /
  DaSiWa V3 INT8 / Krea 2 FP8, Hybrid+Polish, Plan C, krea-reference V11, NeoObscura 1.15, MOSS 1.1 /
  SeedVR2 4K) and video generation, face/outfit swap & upscaling (MiniMax H3 W4A8 + ClipProj 4B +
  native stereo audio, HyperSwap 256 1080p face swap, SeedVR2 7B TDR-safe video upscale).
---

# ComfyUI Krea 2 Studio Runbook (8GB VRAM / 16GB RAM)

Portable runbook for operating a local ComfyUI (`>= 0.46.0`) Krea 2 workflow on consumer 8GB VRAM GPUs (e.g., RTX 4060).

> Before first use, configure `COMFYUI_URL` (default `http://127.0.0.1:8188`) and optionally `COMFYUI_OUTPUT_DIR` in your environment.

## 1. Launch Guardrails (8GB VRAM + 16GB RAM)

Start ComfyUI with:

```bash
python main.py --port 8188 --use-ck-attention --vram-headroom 0.6 --disable-pinned-memory --fast-disk --cache-none
```

- **8GB VRAM Discipline**: Every graph MUST insert `easy cleanGpuUsed` between CLIP encoding, KSampler passes, and `VAEDecodeTiled` / `VAEEncodeTiled (512, 64, 64, 8)`.
- **Cross-VAE Iron Rule**: Never connect latents between Krea 2 (`qwen_image_vae.safetensors`) and MOSS 1.1 (`flux2-vae.safetensors`) or SDXL. Always relay through decoded pixels + `easy cleanGpuUsed`.

## 2. Proven Sampling & Checkpoint Recipes

- **95s Fast Single-Pass Sampling (2.63x faster on 8GB VRAM)**:
  - Checkpoint: `krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors` (`7.50 GB` INT4) for bright/clean anime, or `DasiwaKrea2TurboRaw_darkdesireV3TurboUC_int8.safetensors` for deep dark-gold/gothic. Never run fine-tunes bare (0-LoRA); always pair with `Hybrid+Polish`.
  - Scheduler/Sampler: `Krea2TurboReferenceSigmaSchedulerFromLatent (mu=1.15)` + `BasicGuider` + `SamplerCustomAdvanced` + `er_sde`.
  - **8 steps** = production sweet spot (~95s at `1088×1440` with 7 LoRAs); **6 steps** = rapid seed hunting (~75s).
  - Optional zero-cost precision buff: `Krea2T-Enhancer-Advanced` (`strength=1.15, text_scale=1.10`).

| Recipe | Pass 1 LoRAs | Pass 2 | Best For |
| :--- | :--- | :--- | :--- |
| **`Hybrid+Polish`** | `极光旧梦 0.55` + `wlop 0.35` + `Krea2Rella 0.35` + `light 0.30` + `z3zz4 0.30` + `Afterlight_v1 0.35` + `Detailer-KREA2 0.30` | Single-Pass | Default high-efficiency 2D anime key visual (keep raw-trained utility LoRAs at `0.25–0.40` on Turbo) |
| **`planC`** | `极光旧梦 0.55` + `wlop 0.35` + `Krea2Rella 0.35` + `light 0.30` + `z3zz4 0.30` (`1920×1088`) | Lanczos → `2304×1304` + solo `极光旧梦 (0.80–0.85)`, `euler/simple`, 8 steps, `denoise=0.38–0.40` (no `w10p,`) | Dark-gold / backlit / neon / tarot high-contrast key visuals |
| **`planB` / Single-Pass** | Same hybrid mix (`1920×1088`) | **Skip Pass 2** (use pixel upscale if >2K) | Bright sunlit pastel / multi-character scenes (avoids Pass 2 double-baking) |
| **`NeoObscura 1.15`** | Solo `KR2_NeoObscura_10 (1.15)` | Single-Pass (`1088×1440`, 10 steps) | Surreal fine-art expressionist posters (`Illustration image :, Poster, digital art`, zero anime ink-line keywords) |

## 3. Reference Images, Multi-Character, Costume Swap & Inpainting (`krea-reference` V11)

- **Single Character (`1B` Dual-Card)**: Card 1 subject (`0.90–1.00`, `preserve same subject`) + optional Card 2 clean style (`0.80–0.90`, `avoid copying subject`). Never push a lone subject card `>= 1.2`.
- **Multi-Character (`1B-Multi`)**: Normalize each character onto a pure-white background (`0.90` each); keep `Balance strong cards="off - use my values"`; explicitly bind `Input 1..N` to distinct 3D zones; visually verify every reference image before drafting colors in the prompt (`Written prompt strength=1.15`); stop after Pass 1 for bright scenes.
- **Costume Swap (`1B-Swap`)**: Head-only identity card (`1.00`, white out torso/old clothes) + neck-down outfit card (`0.72`, zero reference head) + framing (`0.62`, `early layout only`) + style (`0.80`).
- **NeoObscura + V11**: Unlock layout/style (`How strongly 0.72`, `Early layout 0.15`, `Style reach 0.25`, `Structure 0.40`, `Prompt strength 1.25`).
- **Full-Canvas Inpainting**: Never blind-crop without full-canvas scale context. Paint a feathered mask (`10–12px`) on the full canvas, run `SetLatentNoiseMask` + `DifferentialDiffusion` + solo `极光旧梦 (0.72–0.80)` (`denoise 0.65–0.75` for hands, `0.90–0.92` for erasing background ghosts), and composite back onto the original PNG with `ImageCompositeMasked`.

## 4. `cfg=1.0` Prompt Engineering & Visual QC

- Avoid contrast-killing words (`restrained`, `soft`, `subtle`, long `NEVER/ZERO` walls). Use bold positive camera grammar, explicit 3D architectural physics anchors, explicit 3–4 color percentages, and resolve both arms and five-fingered hands.
- Always visually inspect every generated image/video before concluding: check perspective drama, 3D architectural physics, grounded footwear, clean five-fingered hands, and strict reference fidelity.

## 5. Video Generation, Face/Outfit Swap & Upscaling (Workflows `11`–`17`)

- **MiniMax H3 T2V / I2V (`11` / `12`)**:
  - Stack: `minimax_h3_fl2va_pruned-w4a8_convrot_pruned.safetensors` + stock `CLIPLoader(qwen3vl_4b_fp8_scaled.safetensors, type="krea2")` → `ClipProjApply(mmh3-4b-ClipProj-v3.1-mlp.safetensors)` (NEVER use resident all-in-one loader on a single 8GB GPU) + `minimax_h3_video_vae_int8_convrot.safetensors` + `minimax_h3_audio_vae_fp32.safetensors`.
  - Safe defaults: `0.4 MP` (`864×480` @ 16:9), `3s` (`73 frames` on `17k+5` grid @ 24fps), `turbo_mode=True` (`8 steps`, `res_multistep`, ~126s). Toggle `turbo_mode=False` (`20 steps`, `euler`) for maximum fidelity or external custom LoRAs (`0.85`; or `0.65–0.75` under Turbo).
  - API submission: flatten frontend Subgraph workflows (`11`/`12`) into standard API nodes before `POST /prompt`.
- **Video Outfit Swap (`13`) & Face Swap (`14`+`15` vs `16`)**:
  - Outfit swap (`13`): 2-step workflow — swap Frame 0 cleanly first (e.g. workflow `02`), then pass as `<Picture 1>` into `Ref2VA` + `MiniMaxH3AddGuide (frame_idx=0)` to lock clothing from `0.00s`.
  - Standard e-commerce face swap (`16`, `ComfyUI-HyperSwap-Lite`): **~38s** for 3s 1080p (73f), 100% lossless product/text/clothes/audio, scales to 15–60s clips.
  - Full-head relighting / hairstyle change (`14` + `15`): `14` MOSS Edit Frame-0 swap MUST keep `moss_image_sft_4_steps_lora_v2` + `6 steps` + `CFG 1.0` (~39s vs ~39 min at 20 steps CFG 4.0); feed output into `15` Ref2VA dual-image workflow.
- **SeedVR2 7B Video Upscale (`17`)**:
  - Keep the 8GB TDR-safe preset (`720/1280`, `batch_size=5`, `temporal_overlap=2`, `blocks_to_swap=32`, VAE tiled `512/64`). NEVER run `1080/1920` with `batch_size=5` on 8GB VRAM (triggers Windows GPU TDR reset); drop to `batch_size=1, temporal_overlap=0` if 1080p is strictly required.
