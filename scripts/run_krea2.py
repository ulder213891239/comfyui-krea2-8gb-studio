"""Reusable 8GB-VRAM-safe Krea 2 runner for local ComfyUI (default http://127.0.0.1:8188).

Usage examples:
  Check server status:
    python scripts/run_krea2.py --check

  Run default Plan C (Pass 1 Hybrid Mix -> Pass 2 Solo Aurora 0.85):
    python scripts/run_krea2.py --recipe planC --prompt-file prompt.txt --prefix Krea2/shot_PlanC_2304

  Run Cat Tower INT4 + Hybrid+Polish:
    python scripts/run_krea2.py --recipe hybridPolish --single-pass --width1 1088 --height1 1440 --prompt-file prompt.txt

Environment overrides:
  COMFYUI_URL        ComfyUI server URL (default: http://127.0.0.1:8188)
  COMFYUI_OUTPUT_DIR Local ComfyUI output directory for printing saved file paths (optional)
"""

import argparse
import json
import os
import random
import sys
import time
import urllib.request

DEFAULT_COMFY_URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
DEFAULT_OUTPUT_ROOT = os.environ.get("COMFYUI_OUTPUT_DIR", "")

AURORA_LORA = "krea2_auroraNostalgia(极光旧梦)-AURORAL-1.1.safetensors"
FIVE_LORA_STACK = [
    ("wlop_c1-st4000.safetensors", 0.40),
    ("light_c1-st2000.safetensors", 0.45),
    ("Krea2Rella_c1-st8000.safetensors", 0.40),
    ("krea2-midj_c1-st3000.safetensors", 0.50),
    ("z3zz4-k2-4_c1-st5000.safetensors", 0.55),
]
HYBRID_MIX_STACK = [
    (AURORA_LORA, 0.55),
    ("wlop_c1-st4000.safetensors", 0.35),
    ("Krea2Rella_c1-st8000.safetensors", 0.35),
    ("light_c1-st2000.safetensors", 0.30),
    ("z3zz4-k2-4_c1-st5000.safetensors", 0.30),
]
HYBRID_POLISH_STACK = HYBRID_MIX_STACK + [
    ("Afterlight_v1.safetensors", 0.35),
    ("Detailer-KREA2.safetensors", 0.30),
]
CAT_TOWER_UNET = "krea2_cat_tower_turbo_int4_convrot_v1.0.safetensors"
DASIWA_V3_UNET = "DasiwaKrea2TurboRaw_darkdesireV3TurboUC_int8.safetensors"
OFFICIAL_FP8_UNET = "krea2_turbo_fp8.safetensors"


def check_server(comfy_url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{comfy_url}/system_stats", timeout=5) as r:
            stats = json.loads(r.read().decode("utf-8"))
        ver = stats.get("system", {}).get("comfyui_version", "unknown")
        devs = stats.get("devices", [])
        vram_free = round(devs[0]["vram_free"] / 1024 / 1024) if devs else -1
        vram_total = round(devs[0]["vram_total"] / 1024 / 1024) if devs else -1
        print(f"ComfyUI ALIVE: v{ver} | VRAM free: {vram_free}/{vram_total} MB", flush=True)
        return True
    except Exception as e:
        print(f"ComfyUI OFFLINE ({comfy_url}): {e}", flush=True)
        return False


def strip_w10p(text: str) -> str:
    t = text.strip()
    if t.lower().startswith("w10p,"):
        return t[5:].lstrip()
    return t


def add_loras(graph: dict, start_id: int, base_ref: list, stack: list) -> list:
    cur = base_ref
    nid = start_id
    for lora_name, strength in stack:
        graph[str(nid)] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": cur,
                "lora_name": lora_name,
                "strength_model": float(strength),
            },
        }
        cur = [str(nid), 0]
        nid += 1
    return cur


def stack_uses_wlop(stack: list) -> bool:
    return any("wlop" in name.lower() for name, _ in stack)


def build_graph(
    recipe: str,
    raw_prompt: str,
    prefix: str,
    seed1: int,
    seed2: int,
    width1: int,
    height1: int,
    width2: int,
    height2: int,
    steps1: int,
    steps2: int,
    denoise2: float,
    aurora_weight: float | None,
    unet_override: str | None = None,
    single_pass: bool = False,
) -> dict:
    unet_name = OFFICIAL_FP8_UNET
    clean_prompt = strip_w10p(raw_prompt)
    wlop_prompt = "w10p, " + clean_prompt

    if recipe == "planC":
        pass1_stack = HYBRID_MIX_STACK
        pass2_stack = [(AURORA_LORA, aurora_weight if aurora_weight is not None else 0.85)]
    elif recipe == "planA":
        pass1_stack = FIVE_LORA_STACK
        pass2_stack = [(AURORA_LORA, aurora_weight if aurora_weight is not None else 0.90)]
    elif recipe == "planB":
        pass1_stack = HYBRID_MIX_STACK
        pass2_stack = None
    elif recipe == "hybridPolish":
        pass1_stack = HYBRID_POLISH_STACK
        pass2_stack = None
        unet_name = CAT_TOWER_UNET
    elif recipe == "5lora":
        pass1_stack = FIVE_LORA_STACK
        pass2_stack = None
    elif recipe == "aurora":
        w = aurora_weight if aurora_weight is not None else 0.85
        pass1_stack = [(AURORA_LORA, w)]
        pass2_stack = None
    else:
        raise ValueError(f"Unknown recipe: {recipe}")

    if unet_override:
        unet_name = unet_override

    graph = {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {
                "unet_name": unet_name,
                "weight_dtype": "default",
            },
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {
                "clip_name": "qwen3vl_4b_fp8_scaled.safetensors",
                "type": "krea2",
                "device": "default",
            },
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": "qwen_image_vae.safetensors"},
        },
        "5": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": "", "clip": ["2", 0]},
        },
    }

    p1_model = add_loras(graph, 11, ["1", 0], pass1_stack)
    p1_text = wlop_prompt if stack_uses_wlop(pass1_stack) else clean_prompt
    graph["4"] = {
        "class_type": "CLIPTextEncode",
        "inputs": {"text": p1_text, "clip": ["2", 0]},
    }
    graph["6"] = {
        "class_type": "easy cleanGpuUsed",
        "inputs": {"anything": ["4", 0]},
    }

    graph.update(
        {
            "7": {
                "class_type": "EmptyLatentImage",
                "inputs": {"width": width1, "height": height1, "batch_size": 1},
            },
            "8": {
                "class_type": "KSampler",
                "inputs": {
                    "model": p1_model,
                    "positive": ["6", 0],
                    "negative": ["5", 0],
                    "latent_image": ["7", 0],
                    "seed": seed1,
                    "steps": steps1,
                    "cfg": 1.0,
                    "sampler_name": "er_sde",
                    "scheduler": "simple",
                    "denoise": 1.0,
                },
            },
            "9": {
                "class_type": "easy cleanGpuUsed",
                "inputs": {"anything": ["8", 0]},
            },
            "10": {
                "class_type": "VAEDecodeTiled",
                "inputs": {
                    "samples": ["9", 0],
                    "vae": ["3", 0],
                    "tile_size": 512,
                    "overlap": 64,
                    "temporal_size": 64,
                    "temporal_overlap": 8,
                },
            },
        }
    )

    if single_pass:
        graph["25"] = {
            "class_type": "SaveImage",
            "inputs": {"images": ["10", 0], "filename_prefix": prefix},
        }
        return graph

    if pass2_stack is None:
        p2_model = p1_model
        p2_pos = ["6", 0]
    else:
        p2_model = add_loras(graph, 31, ["1", 0], pass2_stack)
        p2_text = wlop_prompt if stack_uses_wlop(pass2_stack) else clean_prompt
        if p2_text == p1_text:
            p2_pos = ["6", 0]
        else:
            graph["40"] = {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": p2_text, "clip": ["2", 0]},
            }
            p2_pos = ["40", 0]

    graph.update(
        {
            "20": {
                "class_type": "ImageScale",
                "inputs": {
                    "image": ["10", 0],
                    "upscale_method": "lanczos",
                    "width": width2,
                    "height": height2,
                    "crop": "disabled",
                },
            },
            "21": {
                "class_type": "VAEEncodeTiled",
                "inputs": {
                    "pixels": ["20", 0],
                    "vae": ["3", 0],
                    "tile_size": 512,
                    "overlap": 64,
                    "temporal_size": 64,
                    "temporal_overlap": 8,
                },
            },
            "210": {
                "class_type": "easy cleanGpuUsed",
                "inputs": {"anything": ["21", 0]},
            },
            "22": {
                "class_type": "KSampler",
                "inputs": {
                    "model": p2_model,
                    "positive": p2_pos,
                    "negative": ["5", 0],
                    "latent_image": ["210", 0],
                    "seed": seed2,
                    "steps": steps2,
                    "cfg": 1.0,
                    "sampler_name": "euler",
                    "scheduler": "simple",
                    "denoise": denoise2,
                },
            },
            "23": {
                "class_type": "easy cleanGpuUsed",
                "inputs": {"anything": ["22", 0]},
            },
            "24": {
                "class_type": "VAEDecodeTiled",
                "inputs": {
                    "samples": ["23", 0],
                    "vae": ["3", 0],
                    "tile_size": 512,
                    "overlap": 64,
                    "temporal_size": 64,
                    "temporal_overlap": 8,
                },
            },
            "25": {
                "class_type": "SaveImage",
                "inputs": {"images": ["24", 0], "filename_prefix": prefix},
            },
        }
    )
    return graph


def queue_and_wait(comfy_url: str, output_root: str, graph: dict, label: str) -> int:
    req = urllib.request.Request(
        f"{comfy_url}/prompt",
        data=json.dumps({"prompt": graph}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode("utf-8"))
    pid = res["prompt_id"]
    print(f"[{label}] Queued prompt_id: {pid}", flush=True)

    t0 = time.time()
    while True:
        time.sleep(5)
        with urllib.request.urlopen(f"{comfy_url}/history/{pid}", timeout=10) as r:
            hist = json.loads(r.read().decode("utf-8"))
        if pid in hist:
            status = hist[pid].get("status", {})
            outputs = hist[pid].get("outputs", {})
            status_str = status.get("status_str")
            print(f"[{label}] Done in {time.time() - t0:.1f}s | status={status_str}", flush=True)
            if status_str == "error":
                print(f"[{label}] ERROR: {json.dumps(status, ensure_ascii=False)}", flush=True)
                return 1
            for _, out in outputs.items():
                for im in out.get("images", []):
                    rel = os.path.join(im.get("subfolder", ""), im["filename"])
                    full_path = os.path.join(output_root, rel) if output_root else rel
                    print(f"[{label}] IMAGE: {full_path}", flush=True)
            return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run 8GB-VRAM-safe Krea 2 generation via ComfyUI API.")
    parser.add_argument("--url", default=DEFAULT_COMFY_URL, help="ComfyUI server URL (default: http://127.0.0.1:8188).")
    parser.add_argument("--output-root", default=DEFAULT_OUTPUT_ROOT, help="Optional ComfyUI output root path.")
    parser.add_argument("--check", action="store_true", help="Check if ComfyUI server is alive.")
    parser.add_argument(
        "--recipe",
        choices=["planC", "planA", "planB", "hybridPolish", "5lora", "aurora"],
        default="planC",
        help="Proven LoRA recipe (default: planC).",
    )
    parser.add_argument("--unet", default=None, help="Optional UNET safetensors override.")
    parser.add_argument("--single-pass", action="store_true", help="Stop after Pass 1 (skip Lanczos + Pass 2).")
    parser.add_argument("--prompt-file", help="Path to UTF-8 prompt text file.")
    parser.add_argument("--prefix", default="Krea2_Studio/krea2_out", help="ComfyUI SaveImage filename_prefix.")
    parser.add_argument("--seed1", type=int, default=None, help="Pass 1 seed (random if omitted).")
    parser.add_argument("--seed2", type=int, default=None, help="Pass 2 seed (seed1 + 1 if omitted).")
    parser.add_argument("--width1", type=int, default=1920)
    parser.add_argument("--height1", type=int, default=1088)
    parser.add_argument("--width2", type=int, default=2304)
    parser.add_argument("--height2", type=int, default=1304)
    parser.add_argument("--steps1", type=int, default=12)
    parser.add_argument("--steps2", type=int, default=8)
    parser.add_argument("--denoise2", type=float, default=0.40)
    parser.add_argument("--aurora-weight", type=float, default=None, help="Override Aurora Pass 2/solo strength.")
    args = parser.parse_args()

    comfy_url = args.url.rstrip("/")
    if args.check:
        return 0 if check_server(comfy_url) else 1

    if not args.prompt_file:
        parser.error("--prompt-file is required unless --check is used.")

    if not check_server(comfy_url):
        return 1

    with open(args.prompt_file, "r", encoding="utf-8") as f:
        raw_prompt = f.read()

    seed1 = args.seed1 if args.seed1 is not None else random.randint(10_000_000, 999_999_999)
    seed2 = args.seed2 if args.seed2 is not None else seed1 + 1
    print(f"[{args.recipe}] Seeds: pass1={seed1}, pass2={seed2}", flush=True)

    graph = build_graph(
        recipe=args.recipe,
        raw_prompt=raw_prompt,
        prefix=args.prefix,
        seed1=seed1,
        seed2=seed2,
        width1=args.width1,
        height1=args.height1,
        width2=args.width2,
        height2=args.height2,
        steps1=args.steps1,
        steps2=args.steps2,
        denoise2=args.denoise2,
        aurora_weight=args.aurora_weight,
        unet_override=args.unet,
        single_pass=args.single_pass,
    )
    return queue_and_wait(comfy_url, args.output_root, graph, args.recipe)


if __name__ == "__main__":
    sys.exit(main())
