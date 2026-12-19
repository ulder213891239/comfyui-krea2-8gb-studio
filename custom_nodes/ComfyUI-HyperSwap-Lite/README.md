# ComfyUI-HyperSwap-Lite

轻量级纯 ONNX GPU 人脸替换 ComfyUI V3 节点（仅单文件 `__init__.py`，零重依赖），配合工作流 [`16_HyperSwap256_1080p极速电商视频换脸_38秒.json`](../../workflows/16_HyperSwap256_1080p极速电商视频换脸_38秒.json) 在 **RTX 4060 8GB** 上实现 **38 秒 1080p（73 帧）极速换脸**，100% 无损保留原始服装、商品文字、Logo 与背景像素。

## 管线架构

```text
RetinaFace-10G (人脸检测 + 时序平滑)
  -> ArcFace-W600K-R50 (身份特征提取)
  -> HyperSwap-1a-256 (256px 高清人脸替换)
  -> XSeg2 (手/发丝/商品遮挡避让蒙版)
  -> LAB 色彩空间肤色光影匹配
  -> GPEN-BFR-512 (512px 五官细节恢复)
```

## 安装步骤

1. 将整个 `ComfyUI-HyperSwap-Lite` 文件夹复制到 `ComfyUI/custom_nodes/ComfyUI-HyperSwap-Lite/`。
2. 在 ComfyUI 所用的 Python 虚拟环境中安装 `onnxruntime-gpu` 与 `opencv-python`（如尚未安装）：
   ```bash
   pip install onnxruntime-gpu opencv-python
   ```
   > Windows 环境下，节点会自动把 PyTorch 自带的 CUDA / cuDNN DLL 目录加入搜索路径（`os.add_dll_directory`），避免找不到 `cudnn` 退回 CPU。
3. 下载以下 5 个标准 ONNX 模型并放入 **`ComfyUI/models/hyperswap/`**（**本仓库不含任何模型权重**）：

| 文件名 | 大小 | 用途 | 开源参考来源 |
| :--- | :---: | :--- | :--- |
| `hyperswap_1a_256.onnx` | ~384 MB | 256px 人脸替换主模型 | [FaceFusion `models-3.3.0`](https://huggingface.co/facefusion/models-3.3.0) |
| `retinaface_10g.onnx` | ~16 MB | 人脸检测与 5 点关键点定位 | [FaceFusion `models-3.0.0`](https://huggingface.co/facefusion/models-3.0.0) |
| `arcface_w600k_r50.onnx` | ~166 MB | 人脸身份 Embedding 提取 | [FaceFusion `models-3.0.0`](https://huggingface.co/facefusion/models-3.0.0) |
| `xseg_2.onnx` | ~67 MB | 手部/商品/发丝遮挡避让蒙版 | [FaceFusion `models-3.1.0`](https://huggingface.co/facefusion/models-3.1.0) |
| `gpen_bfr_512.onnx` | ~271 MB | 512px 五官纹理与锐度恢复 | [FaceFusion `models-3.0.0`](https://huggingface.co/facefusion/models-3.0.0) |

4. 重启 ComfyUI，在节点列表 `image/faceswap` 下即可找到 **`HyperSwap 256 Face Swap (Image/Video)`**。

## 关键参数说明

- `restore_strength`（默认 `0.70`）：GPEN-BFR-512 人脸细节恢复权重（偏磨皮降到 `0.50`，源视频较糊提至 `0.85`）。
- `color_match`（默认 `0.35`）：LAB 空间环境光/肤色匹配强度（强色温场景提至 `0.45–0.55`）。
- `mask_blur`（默认 `0.25`）：人脸融合边缘羽化比例。
- `use_xseg_occlusion`（默认 `True`）：开启 XSeg2 遮挡蒙版，防止举手或展示商品遮挡面部时贴皮穿模。
- `target_face_index`（默认 `0`）：多张人脸时按面积从大到小选择目标脸索引。
