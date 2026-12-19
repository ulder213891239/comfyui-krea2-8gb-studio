import os
from pathlib import Path

import cv2
import numpy as np
import torch
from typing_extensions import override

# Ensure PyTorch's bundled CUDA 13 / cuDNN 9 DLLs are visible to onnxruntime-gpu on Windows
_TORCH_LIB = Path(torch.__file__).parent / "lib"
if _TORCH_LIB.is_dir() and hasattr(os, "add_dll_directory"):
    os.add_dll_directory(str(_TORCH_LIB))

import onnxruntime as ort
from comfy_api.latest import ComfyExtension, io

ort.set_default_logger_severity(3)

MODEL_DIR = Path(__file__).resolve().parents[2] / "models" / "hyperswap"

WARP_TEMPLATES = {
    "arcface_112_v2": np.array(
        [
            [0.34191607, 0.46157411],
            [0.65653393, 0.45983393],
            [0.50022500, 0.64050536],
            [0.37097589, 0.82469196],
            [0.63151696, 0.82325089],
        ],
        dtype=np.float32,
    ),
    "arcface_128": np.array(
        [
            [0.36167656, 0.40387734],
            [0.63696719, 0.40235469],
            [0.50019687, 0.56044219],
            [0.38710391, 0.72160547],
            [0.61507734, 0.72034453],
        ],
        dtype=np.float32,
    ),
    "ffhq_512": np.array(
        [
            [0.37691676, 0.46864664],
            [0.62285697, 0.46912813],
            [0.50123859, 0.61331904],
            [0.39308822, 0.72541100],
            [0.61150205, 0.72490465],
        ],
        dtype=np.float32,
    ),
}


def _make_session(filename: str) -> ort.InferenceSession:
    path = MODEL_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Missing ONNX model: {path}")
    providers = []
    avail = ort.get_available_providers()
    if "CUDAExecutionProvider" in avail:
        providers.append(("CUDAExecutionProvider", {"arena_extend_strategy": "kSameAsRequested"}))
    providers.append("CPUExecutionProvider")
    return ort.InferenceSession(str(path), providers=providers)


def _create_anchors(stride: int, num_anchors: int, fh: int, fw: int) -> np.ndarray:
    cy, cx = np.mgrid[:fh, :fw]
    centers = np.stack((cx, cy), axis=-1).astype(np.float32) * stride
    if num_anchors > 1:
        centers = np.stack([centers] * num_anchors, axis=-2).reshape((-1, 2))
    else:
        centers = centers.reshape((-1, 2))
    return centers


def _nms(boxes: np.ndarray, scores: np.ndarray, iou_thresh: float = 0.4) -> list[int]:
    x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    areas = np.maximum(0.0, x2 - x1 + 1.0) * np.maximum(0.0, y2 - y1 + 1.0)
    order = scores.argsort()[::-1]
    keep = []
    while order.size > 0:
        i = int(order[0])
        keep.append(i)
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        inter = np.maximum(0.0, xx2 - xx1 + 1.0) * np.maximum(0.0, yy2 - yy1 + 1.0)
        iou = inter / (areas[i] + areas[order[1:]] - inter + 1e-6)
        order = order[np.where(iou <= iou_thresh)[0] + 1]
    return keep


def _detect_faces(det_sess: ort.InferenceSession, bgr: np.ndarray, score_thresh: float = 0.45):
    det_size = 640
    h, w = bgr.shape[:2]
    scale = min(det_size / w, det_size / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((det_size, det_size, 3), dtype=np.float32)
    canvas[:nh, :nw, :] = resized
    inp = ((canvas - 127.5) / 128.0).transpose(2, 0, 1)[None, ...].astype(np.float32)

    out = det_sess.run(None, {det_sess.get_inputs()[0].name: inp})
    rx, ry = w / nw, h / nh
    boxes_list, scores_list, kps_list = [], [], []
    for idx, stride in enumerate((8, 16, 32)):
        scores = out[idx][:, 0]
        keep = np.where(scores >= score_thresh)[0]
        if keep.size == 0:
            continue
        anchors = _create_anchors(stride, 2, det_size // stride, det_size // stride)
        b = out[idx + 3][keep] * stride
        a = anchors[keep]
        x1 = (a[:, 0] - b[:, 0]) * rx
        y1 = (a[:, 1] - b[:, 1]) * ry
        x2 = (a[:, 0] + b[:, 2]) * rx
        y2 = (a[:, 1] + b[:, 3]) * ry
        boxes_list.append(np.stack([x1, y1, x2, y2], axis=-1))
        scores_list.append(scores[keep])
        k = out[idx + 6][keep] * stride
        kps = np.empty((keep.size, 5, 2), dtype=np.float32)
        for p in range(5):
            kps[:, p, 0] = (a[:, 0] + k[:, p * 2]) * rx
            kps[:, p, 1] = (a[:, 1] + k[:, p * 2 + 1]) * ry
        kps_list.append(kps)

    if not boxes_list:
        return []
    boxes = np.concatenate(boxes_list, axis=0)
    scores = np.concatenate(scores_list, axis=0)
    kps = np.concatenate(kps_list, axis=0)
    keep = _nms(boxes, scores, 0.4)
    faces = []
    for i in keep:
        area = float(max(0.0, boxes[i, 2] - boxes[i, 0]) * max(0.0, boxes[i, 3] - boxes[i, 1]))
        faces.append({"bbox": boxes[i], "score": float(scores[i]), "kps": kps[i], "area": area})
    faces.sort(key=lambda f: f["area"], reverse=True)
    return faces


def _warp_face(bgr: np.ndarray, kps: np.ndarray, template_name: str, size: int):
    dst = WARP_TEMPLATES[template_name] * float(size)
    mat, _ = cv2.estimateAffinePartial2D(kps, dst, method=cv2.RANSAC, ransacReprojThreshold=100.0)
    crop = cv2.warpAffine(bgr, mat, (size, size), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_AREA)
    return crop, mat


def _calc_embedding(rec_sess: ort.InferenceSession, bgr: np.ndarray, kps: np.ndarray) -> np.ndarray:
    crop, _ = _warp_face(bgr, kps, "arcface_112_v2", 112)
    inp = (crop.astype(np.float32) / 127.5 - 1.0)[:, :, ::-1].transpose(2, 0, 1)[None, ...]
    emb = rec_sess.run(None, {rec_sess.get_inputs()[0].name: inp})[0].ravel().astype(np.float32)
    emb = emb / (np.linalg.norm(emb) + 1e-8)
    return emb.reshape(1, -1)


def _create_box_mask(size: int, blur: float = 0.28, pad: float = 0.04) -> np.ndarray:
    mask = np.ones((size, size), dtype=np.float32)
    p = max(1, int(size * pad))
    mask[:p, :] = 0.0
    mask[-p:, :] = 0.0
    mask[:, :p] = 0.0
    mask[:, -p:] = 0.0
    k = max(3, int(size * blur) | 1)
    mask = cv2.GaussianBlur(mask, (k, k), 0)
    return np.clip(mask, 0.0, 1.0)


def _xseg_mask(xseg_sess: ort.InferenceSession, crop_bgr: np.ndarray, blur_k: int = 15) -> np.ndarray:
    h, w = crop_bgr.shape[:2]
    inp = cv2.resize(crop_bgr, (256, 256), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    out = xseg_sess.run(None, {xseg_sess.get_inputs()[0].name: inp[None, ...]})[0][0, :, :, 0]
    mask = np.clip(out, 0.0, 1.0).astype(np.float32)
    mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_LINEAR)
    k = max(3, blur_k | 1)
    mask = cv2.GaussianBlur(mask, (k, k), 0)
    return np.clip(mask, 0.0, 1.0)


def _color_match_lab(swapped_bgr: np.ndarray, target_bgr: np.ndarray, mask: np.ndarray, strength: float) -> np.ndarray:
    if strength <= 0.0:
        return swapped_bgr
    m = mask > 0.35
    if int(m.sum()) < 64:
        return swapped_bgr
    src_lab = cv2.cvtColor(swapped_bgr.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    tgt_lab = cv2.cvtColor(target_bgr.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    out_lab = src_lab.copy()
    for ch in range(3):
        s_vals = src_lab[:, :, ch][m]
        t_vals = tgt_lab[:, :, ch][m]
        s_mean, s_std = float(s_vals.mean()), float(s_vals.std()) + 1e-4
        t_mean, t_std = float(t_vals.mean()), float(t_vals.std()) + 1e-4
        ratio = np.clip(t_std / s_std, 0.75, 1.35)
        matched = (src_lab[:, :, ch] - s_mean) * ratio + t_mean
        out_lab[:, :, ch] = src_lab[:, :, ch] * (1.0 - strength) + matched * strength
    out_lab = np.clip(out_lab, 0, 255).astype(np.uint8)
    return cv2.cvtColor(out_lab, cv2.COLOR_LAB2BGR).astype(np.float32)


def _paste_back(frame_bgr: np.ndarray, crop_bgr: np.ndarray, mask: np.ndarray, mat: np.ndarray) -> np.ndarray:
    h, w = frame_bgr.shape[:2]
    inv = cv2.invertAffineTransform(mat)
    warped_face = cv2.warpAffine(crop_bgr, inv, (w, h), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_CUBIC)
    warped_mask = cv2.warpAffine(mask, inv, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    warped_mask = np.clip(warped_mask, 0.0, 1.0)[:, :, None]
    out = frame_bgr.astype(np.float32) * (1.0 - warped_mask) + warped_face.astype(np.float32) * warped_mask
    return np.clip(out, 0, 255).astype(np.uint8)


class HyperSwapFaceSwap(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="HyperSwapFaceSwap",
            display_name="HyperSwap 256 Face Swap (Image/Video)",
            category="image/faceswap",
            description="Pure-ONNX GPU face swap using RetinaFace + ArcFace + HyperSwap-1a-256 + XSeg2 occlusion mask + GPEN-BFR-512 restoration. Preserves 100% of original clothing, products, and background pixels.",
            inputs=[
                io.Image.Input("target_images", tooltip="Target image or video frames [B, H, W, C]."),
                io.Image.Input("source_face", tooltip="Reference portrait photo of the target model's face."),
                io.Float.Input("restore_strength", default=0.70, min=0.0, max=1.0, step=0.05, tooltip="GPEN-BFR-512 face detail restoration blend (0 = off, 0.65-0.80 recommended)."),
                io.Float.Input("color_match", default=0.35, min=0.0, max=1.0, step=0.05, tooltip="LAB lighting/skin-tone transfer from target frame onto swapped face."),
                io.Float.Input("mask_blur", default=0.25, min=0.05, max=0.60, step=0.05, tooltip="Edge feathering ratio on the face mask."),
                io.Boolean.Input("use_xseg_occlusion", default=True, tooltip="Use XSeg2 occlusion mask to keep hands, hair strands, and held products in front of the face."),
                io.Int.Input("target_face_index", default=0, min=0, max=8, tooltip="Which detected face (sorted largest first) to swap."),
            ],
            outputs=[io.Image.Output(display_name="images")],
        )

    @classmethod
    def execute(
        cls,
        target_images: torch.Tensor,
        source_face: torch.Tensor,
        restore_strength: float = 0.70,
        color_match: float = 0.35,
        mask_blur: float = 0.25,
        use_xseg_occlusion: bool = True,
        target_face_index: int = 0,
    ) -> io.NodeOutput:
        det_sess = _make_session("retinaface_10g.onnx")
        rec_sess = _make_session("arcface_w600k_r50.onnx")
        swap_sess = _make_session("hyperswap_1a_256.onnx")
        xseg_sess = _make_session("xseg_2.onnx") if use_xseg_occlusion else None
        gpen_sess = _make_session("gpen_bfr_512.onnx") if restore_strength > 0.0 else None

        try:
            src_np = (source_face[0, :, :, :3].cpu().numpy() * 255.0).clip(0, 255).astype(np.uint8)
            src_bgr = src_np[:, :, ::-1].copy()
            src_faces = _detect_faces(det_sess, src_bgr, score_thresh=0.40)
            if not src_faces:
                raise ValueError("No face detected in source_face image.")
            src_emb = _calc_embedding(rec_sess, src_bgr, src_faces[0]["kps"])

            box_mask_256 = _create_box_mask(256, blur=mask_blur, pad=0.04)
            box_mask_512 = _create_box_mask(512, blur=mask_blur, pad=0.04)

            batch = target_images.shape[0]
            out_frames = np.empty((batch, target_images.shape[1], target_images.shape[2], 3), dtype=np.float32)

            prev_kps = None
            for i in range(batch):
                tgt_rgb = (target_images[i, :, :, :3].cpu().numpy() * 255.0).clip(0, 255).astype(np.uint8)
                frame_bgr = tgt_rgb[:, :, ::-1].copy()
                faces = _detect_faces(det_sess, frame_bgr, score_thresh=0.40)
                if not faces or target_face_index >= len(faces):
                    out_frames[i] = target_images[i, :, :, :3].cpu().numpy()
                    continue

                kps = faces[target_face_index]["kps"]
                # Gentle temporal landmark smoothing across video frames to prevent micro-jitter
                if prev_kps is not None and np.linalg.norm(kps - prev_kps) < 25.0:
                    kps = 0.75 * kps + 0.25 * prev_kps
                prev_kps = kps.copy()

                crop_bgr, mat_256 = _warp_face(frame_bgr, kps, "arcface_128", 256)
                swap_in = ((crop_bgr[:, :, ::-1].astype(np.float32) / 255.0) - 0.5) / 0.5
                swap_in = swap_in.transpose(2, 0, 1)[None, ...].astype(np.float32)

                swap_outs = swap_sess.run(None, {"source": src_emb, "target": swap_in})
                swapped = swap_outs[0][0].transpose(1, 2, 0) * 0.5 + 0.5
                swapped_bgr = np.clip(swapped, 0.0, 1.0)[:, :, ::-1] * 255.0

                mask = box_mask_256.copy()
                if xseg_sess is not None:
                    occ = _xseg_mask(xseg_sess, crop_bgr, blur_k=15)
                    mask = np.minimum(mask, occ)

                swapped_bgr = _color_match_lab(swapped_bgr, crop_bgr, mask, color_match)
                result_bgr = _paste_back(frame_bgr, swapped_bgr, mask, mat_256)

                if gpen_sess is not None:
                    crop_512, mat_512 = _warp_face(result_bgr, kps, "ffhq_512", 512)
                    g_in = ((crop_512[:, :, ::-1].astype(np.float32) / 255.0) - 0.5) / 0.5
                    g_in = g_in.transpose(2, 0, 1)[None, ...].astype(np.float32)
                    g_out = gpen_sess.run(None, {gpen_sess.get_inputs()[0].name: g_in})[0][0]
                    g_out = np.clip(g_out, -1.0, 1.0)
                    g_bgr = ((g_out + 1.0) * 0.5).transpose(1, 2, 0)[:, :, ::-1] * 255.0

                    m512 = box_mask_512.copy()
                    if xseg_sess is not None:
                        occ512 = _xseg_mask(xseg_sess, crop_512, blur_k=21)
                        m512 = np.minimum(m512, occ512)
                    restored_full = _paste_back(result_bgr, g_bgr, m512, mat_512)
                    result_bgr = cv2.addWeighted(
                        result_bgr, 1.0 - restore_strength, restored_full, restore_strength, 0.0
                    )

                out_frames[i] = result_bgr[:, :, ::-1].astype(np.float32) / 255.0

            return io.NodeOutput(torch.from_numpy(out_frames))
        finally:
            del det_sess, rec_sess, swap_sess, xseg_sess, gpen_sess


class HyperSwapLiteExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [HyperSwapFaceSwap]


async def comfy_entrypoint() -> HyperSwapLiteExtension:
    return HyperSwapLiteExtension()
