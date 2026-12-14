"""Export run_krea2.py recipes as ComfyUI UI-format workflow JSON presets.

Usage:
  python scripts/export_workflows.py
  python scripts/export_workflows.py --out-dir /path/to/ComfyUI/user/default/workflows
"""

import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "workflows"))

sys.path.insert(0, SCRIPT_DIR)
import run_krea2

PROMPT = "在这里写提示词 (do not add w10p, manually; pass 1 adds it automatically when wlop is in the stack)"

SPECS = {
    "UNETLoader": ([], ["MODEL"], ["unet_name", "weight_dtype"]),
    "CLIPLoader": ([], ["CLIP"], ["clip_name", "type", "device"]),
    "VAELoader": ([], ["VAE"], ["vae_name"]),
    "LoraLoaderModelOnly": ([("model", "MODEL")], ["MODEL"], ["lora_name", "strength_model"]),
    "CLIPTextEncode": ([("clip", "CLIP")], ["CONDITIONING"], ["text"]),
    "easy cleanGpuUsed": ([("anything", "*")], ["*"], []),
    "EmptyLatentImage": ([], ["LATENT"], ["width", "height", "batch_size"]),
    "KSampler": (
        [("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")],
        ["LATENT"],
        ["seed", "control_after_generate", "steps", "cfg", "sampler_name", "scheduler", "denoise"],
    ),
    "VAEDecodeTiled": (
        [("samples", "LATENT"), ("vae", "VAE")],
        ["IMAGE"],
        ["tile_size", "overlap", "temporal_size", "temporal_overlap"],
    ),
    "VAEEncodeTiled": (
        [("pixels", "IMAGE"), ("vae", "VAE")],
        ["LATENT"],
        ["tile_size", "overlap", "temporal_size", "temporal_overlap"],
    ),
    "ImageScale": ([("image", "IMAGE")], ["IMAGE"], ["upscale_method", "width", "height", "crop"]),
    "SaveImage": ([("images", "IMAGE")], [], ["filename_prefix"]),
}


def to_ui(graph: dict) -> dict:
    order = sorted(graph, key=int)
    depth = {}

    def get_depth(nid):
        if nid not in depth:
            deps = [v[0] for v in graph[nid]["inputs"].values() if isinstance(v, list)]
            depth[nid] = 1 + max((get_depth(d) for d in deps), default=-1)
        return depth[nid]

    column_rows = {}
    nodes, links = [], []
    ui_id = {nid: i + 1 for i, nid in enumerate(order)}
    out_links = {}
    link_id = 0
    in_links = {}
    for nid in order:
        for name, v in graph[nid]["inputs"].items():
            if isinstance(v, list):
                link_id += 1
                src = graph[v[0]]["class_type"]
                otype = SPECS[src][1][v[1]]
                links.append([link_id, ui_id[v[0]], v[1], ui_id[nid], name, otype])
                out_links.setdefault((v[0], v[1]), []).append(link_id)
                in_links[(nid, name)] = link_id
    for nid in order:
        node = graph[nid]
        ct = node["class_type"]
        link_inputs, outputs, wnames = SPECS[ct]
        col = get_depth(nid)
        row = column_rows.get(col, 0)
        column_rows[col] = row + 1
        widgets = []
        for w in wnames:
            if w == "control_after_generate":
                widgets.append("randomize")
            else:
                widgets.append(node["inputs"][w])
        n = {
            "id": ui_id[nid],
            "type": ct,
            "pos": [40 + col * 380, 40 + row * 260],
            "size": [340, 200 if wnames else 60],
            "flags": {},
            "order": order.index(nid),
            "mode": 0,
            "inputs": [
                {"name": n_, "type": t, "link": in_links.get((nid, n_))} for n_, t in link_inputs
            ],
            "outputs": [
                {"name": t, "type": t, "links": out_links.get((nid, i), []), "slot_index": i}
                for i, t in enumerate(outputs)
            ],
            "properties": {"Node name for S&R": ct},
            "widgets_values": widgets,
        }
        nodes.append(n)
    return {
        "last_node_id": len(nodes),
        "last_link_id": link_id,
        "nodes": nodes,
        "links": links,
        "groups": [],
        "config": {},
        "extra": {},
        "version": 0.4,
    }


PRESETS = [
    ("05_planC_暗金逆光两遍_2304", "planC", False),
    ("06_planB_明亮粉彩单遍_1920", "planB", True),
    ("07_HybridPolish_CatTowerINT4_默认单遍", "hybridPolish", True),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Export run_krea2.py recipes to ComfyUI UI JSON files.")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output directory for workflow JSON files.")
    args = parser.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    for name, recipe, single_pass in PRESETS:
        graph = run_krea2.build_graph(
            recipe=recipe,
            raw_prompt=PROMPT,
            prefix=f"Krea2_Studio/{recipe}",
            seed1=123456789,
            seed2=123456790,
            width1=1920,
            height1=1088,
            width2=2304,
            height2=1304,
            steps1=12,
            steps2=8,
            denoise2=0.40,
            aurora_weight=None,
            single_pass=single_pass,
        )
        path = os.path.join(args.out_dir, name + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(to_ui(graph), f, ensure_ascii=False, indent=1)
        print(f"Exported: {path}")


if __name__ == "__main__":
    main()
