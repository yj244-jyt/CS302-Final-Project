# An Empirical Study of Model Fusion and Structural Guidance for Image Super-Resolution

[![Course](https://img.shields.io/badge/Course-CS302%20Final%20Project-1f6feb)](https://github.com/yj244-jyt/CS302-Final-Project)
[![Task](https://img.shields.io/badge/Task-Image%20Super--Resolution-8b5cf6)](#scope)
[![Model Fusion](https://img.shields.io/badge/Focus-Model%20Fusion-f97316)](#yitian-jin--dg-pft)
[![Structural Guidance](https://img.shields.io/badge/Focus-Structural%20Guidance-10b981)](#kanghua-tang--geometry--guided-sr)

**CS302 Final Project** · **Yitian Jin & Kanghua Tang**

This project studies two complementary ways to improve single-image super-resolution (SR):
using diffusion information to guide a Transformer reconstruction model, and extracting
geometrical information so that reconstructed images preserve structural shape without
hallucinating unsupported details.

The complete implementation, experiment logs, checkpoints, and datasets are maintained in
the two linked external repositories below. This repository is the course-level project
overview and result presentation.

## Project links

| Member | Research question | External experiment repository |
|:--|:--|:--|
| **Yitian Jin** | **Can a diffusion model help a Transformer learn better?**<br>Focus: model inductive bias and diffusion-guided reconstruction. | [DG-PFT](https://github.com/yj244-jyt/DG-PFT) |
| **Kanghua Tang** | **Can geometrical information extraction help a reconstructed SR image inherit its structural shape without hallucinating?**<br>Focus: real-world SR reconstruction. | [geometry-guided-sr](https://github.com/kanghua0127/geometry-guided-sr) |

The external repositories contain the runnable experiment code, reported results, and data
instructions. Please follow their individual README files for environment setup and
reproduction commands.

## Scope

The project compares model fusion and structural guidance under two commonly used SR
settings. They answer different scientific questions and should not be treated as the same
benchmark.

|  | **Bicubic ×4 SR** | **Real-World SR** |
|:--|:--|:--|
| **LR image** | Created by bicubic downsampling an HR image to one quarter of its width and height. | Captured or processed in the real world with an unknown degradation process. |
| **Degradation and data** | Fixed and controlled; paired LR–HR training data can be synthesized from HR images. | May combine blur, noise, JPEG compression, and resizing; real paired data can be difficult to obtain and align. |
| **Goal and value** | Reconstruct pixels under a known setting with a reproducible PSNR/SSIM benchmark. | Restore useful, natural-looking images under varied degradations while retaining fidelity. |
| **Why both matter** | Isolates reconstruction quality under controlled degradation. | Tests practical robustness, where generative priors can restore details but may also invent them. |

## Yitian Jin · DG-PFT

Yitian investigates whether a diffusion model can provide a useful inductive bias for a
focused Transformer. **DG-PFT** injects a frozen diffusion reference into a Progressive
Focused Transformer through a trainable reference encoder and gated cross-attention. The
research question is whether this complementary prior improves reconstruction while the
Transformer remains responsible for precise image restoration.

→ **[Open the DG-PFT experiment repository](https://github.com/yj244-jyt/DG-PFT)**

- **Frozen diffusion reference — SinSR:** generates a one-step ×4 RGB reference
  from the same low-resolution input; its weights remain frozen.
- **Trainable reconstruction — DG-PFT (`822.1K` parameters):** a compact reference
  encoder and windowed cross-attention inject diffusion features into PFT through a
  learnable residual gate initialized at $\gamma_0=0.25$. The PFT backbone and adapter
  train jointly, keeping the Transformer responsible for the final reconstruction.
- **PFT baseline (`792.4K`) and initialization ablation:** compare 50K updates of
  PFT, 50K joint updates of DG-PFT from scratch, and 25K PFT pretraining followed by
  25K joint DG-PFT updates. The latter is labeled **DG-PFT (25K + 25K)** below.

### Bicubic ×4 Results (`219 images`: `Set5` + `Set14` + `B100` + `Urban100`)

| Method | Reconstruction Params¹ | Training Progress | Y-PSNR↑ | Y-SSIM↑ | LPIPS↓ | RGB MAE↓ |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| PFT (baseline) | `792.4K` | 50K | 26.4923 | 0.75330 | 0.30292 | 0.03645 |
| **DG-PFT (Ours)** | `822.1K` | 50K joint | **26.5307** | **0.75473** | **0.30010** | **0.03630** |
| DG-PFT (25K + 25K) | `822.1K` | 25K pretrain + 25K joint | 26.5202 | 0.75427 | 0.30121 | 0.03636 |

DG-PFT improves all four aggregate metrics over the PFT baseline, with a modest
**+0.0384 dB** average Y-PSNR gain. Results average all 219 images equally, using EMA
checkpoints and a four-pixel border crop. PSNR/SSIM use rounded uint8 Y; LPIPS-Alex
and RGB MAE use continuous RGB outputs. ¹ Counts exclude the frozen SinSR generator
and VQ autoencoder. The historical PFT and DG-PFT training runs used different sparse
backward implementations, so this comparison does not isolate diffusion guidance as
the sole cause of the gain. See the experiment repository for the full protocol.

### Selected visual comparisons

Five examples highlight wing contours, vehicle detail, and repeated architectural
structures. Columns compare **Ground truth, PFT, DG-PFT, SinSR, and the
25K + 25K initialization ablation**. As in the geometry-guided comparison below,
the first column marks the detail region with a red box; every model uses the same
crop coordinates. Click the figure to inspect the full-resolution PNG.

<p align="center">
  <a href="assets/dg_pft/dg_pft_visual_compare.png"><img src="assets/dg_pft/dg_pft_visual_compare.png" alt="Five bicubic ×4 examples: full image with red crop box, Ground truth, PFT, DG-PFT, SinSR, and DG-PFT initialized from PFT; identical enlarged regions and full-image Y-PSNR" width="100%"></a>
</p>

These are **deliberately selected favorable examples**, not a random sample or a
replacement for the full benchmark above. Crops were screened for local reconstruction
improvements and visually inspected. The displayed PSNR is measured on the **full
image**, not the highlighted crop. Detail crops use identical nearest-neighbor 4×
enlargement with no sharpening or retouching; SinSR is the exact frozen reference
used by DG-PFT. The figure reuses archived model outputs with verified input and output
hashes. [Figure provenance and crop coordinates](assets/dg_pft/manifest.json) ·
[Per-image figure metrics](assets/dg_pft/selected_metrics.csv)

## Kanghua Tang · geometry-guided SR

Kanghua investigates whether explicit geometrical information can preserve the structural
shape of real-world images during reconstruction. The geometry-guided approach is designed
to improve perceptual structure and reduce unsupported visual hallucination when the input
degradation is unknown.

→ **[Open the geometry-guided-sr experiment repository](https://github.com/kanghua0127/geometry-guided-sr)**

- **Stage 1 — Shared Dual-Draft Structure Predictor (`StructPriorPredictorV2`):** compares
  `PiSA-SR`'s pixel-faithful draft ($I_{\text{pix}}$) and semantic-generative draft
  ($I_{\text{sem}}$) together with frozen `DINOv2-small` features to predict HR-level edge
  orientation fields, HR-distilled semantic tokens, and a spatial soft gate ($g_{\text{lat}}$).
- **Route A — `StructDiff-v4` (`+23.6M` trainable params):** pairs a 9-stage zero-initialized
  SFT pyramid with 16 rank-96 decoupled cross-attention adapters that repurpose `PiSA-SR`'s
  idle empty-prompt `.attn2.` layers to inject HR-distilled visual tokens, gated via latent
  residual fusion so smooth backgrounds stay untouched.
- **Route B — `TangentFlow-v1` (`+1.09M` trainable params, 95% lighter):** applies
  parameter-free 3-step coherent tensor propagation, 4× symmetric `TangentContinuationBlock`
  layers across UNet and VAE Decoder (with exact $\mathbf{t}/-\mathbf{t}$ invariance), and
  2× reliability-biased `DirectionalNonLocalBlock` layers for global orientation retrieval.
- **Training-Free Control ($\beta \in [0, 1]$):** a single inference-time scalar scales all
  zero-initialized residuals ($\beta = 0$ recovers exact `PiSA-SR`; $\beta = 0.5$ achieves the
  best fidelity–perceptual trade-off without retraining).

### Real-World ×4 Results (`Combined-193`: `DRealSR93` + `Urban100_RealDeg`, $\beta = 0.5$)

| Method (1-Step Diffusion) | Trainable Params | Y-PSNR↑ | Y-SSIM↑ | LPIPS↓ | DISTS↓ | MUSIQ↑ | CLIPIQA↑ | NIQE↓ | Ori°↓ | P5↑ | Latency (RTX 3090) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| SinSR (CVPR'24) | Full (`173.9M`) | 24.65 | 0.6388 | 0.3403 | 0.2391 | 61.26 | 0.637 | 6.392 | 19.86 | 3.031 | 202.5 ms |
| PiSA-SR (CVPR'25, Base) | `0` (frozen) | 24.60 | 0.6686 | 0.2712 | 0.2040 | **68.86** | 0.680 | 5.854 | 15.88 | 3.308 | 119.1 ms |
| NoGeo Baseline (FiLM, w/o geo) | — | 25.11 | 0.6779 | 0.2647 | 0.2016 | 67.32 | 0.659 | 6.028 | 15.94 | 3.263 | — |
| **StructDiff-v4 (Ours, Route A)** | `+23.60M` | 24.81 | 0.6631 | 0.2643 | **0.2014** | 68.51 | **0.693** | **5.806** | 15.84 | **3.332** | 421.5 ms |
| **TangentFlow-v1 (Ours, Route B)** | **`+1.09M`** | **25.16** | **0.6781** | **0.2554** | 0.2048 | 66.62 | 0.645 | 5.882 | **15.67** | 3.262 | 398.5 ms |

Both routes outperform same-track 1-step SOTA `SinSR` on all **9/9** metrics and together win
**8/9** best metrics over `PiSA-SR` and the `NoGeo` baseline (`TangentFlow-v1` leads in
fidelity and orientation accuracy with only `+1.09M` params; `StructDiff-v4` leads in
perceptual and composite `P5` quality), while requiring only `4.3–4.5 GB` peak VRAM at
`512 × 512`.

<p align="center">
  <img src="https://raw.githubusercontent.com/kanghua0127/geometry-guided-sr/main/docs/figures/realworld193_visual_compare.png" alt="Real-World Combined-193 qualitative comparison" width="100%">
</p>

## Main conclusion: why can a Transformer score higher PSNR than a diffusion model?

The comparison is meaningful only after matching the task and data distribution. A
Transformer trained specifically for bicubic ×4 SR is optimized for pixel-accurate paired
reconstruction, so it can achieve higher PSNR on that controlled benchmark. Diffusion-based
systems and other generative SR models often target real-world SR, where the degradation is
unknown and perceptual plausibility matters in addition to pixel fidelity. The models are
therefore learning different distributions and are trained and evaluated on different
datasets. A higher PSNR in the bicubic setting does not imply that the same model is better
for real-world restoration.

## Interesting experiment: large-scale image generation for SR

We also tested how a large-scale image generation model performs when used as a
super-resolution system. The prompt below asks the model to increase resolution while
preserving the source composition and identity. The generated image and the paired Set5
reference images are included for visual inspection.

<details>
<summary><strong>Prompt used</strong></summary>

<pre><code>Apply professional-grade super-resolution reconstruction to the input image and upscale it to [4K / 8K / 4× the original resolution].
Strictly preserve the original composition, subject, identity, facial features, pose, proportions, color relationships, lighting direction, and artistic style. Recover only details that plausibly exist in the source, including natural textures and clean edges. Reduce blur, noise, compression artifacts, jagged edges, color banding, and low-resolution distortions. Enhance hair, skin, fabric, material, and background details so the image looks natural, clean, sharp, and realistic.
Do not redesign the image. Do not add or remove objects. Do not change the person’s expression, age, clothing, or background. Do not generate text or details that are absent from the original. Avoid excessive sharpening, plastic-looking skin, halos, double edges, painterly effects, and artificial textures. The final result should look as if it were captured with a high-quality camera or exported directly from the original high-resolution source, rather than noticeably re-rendered by AI.</code></pre>
</details>

### Nano Banana Pro vs DG-PFT

The comparison table below records the visual and evaluation comparison used in the
course presentation.

<p align="center">
  <img src="assets/nano_banana_pro_vs_dg_pft_table.png" alt="Nano Banana Pro versus DG-PFT evaluation table" width="100%">
</p>

### Example images and resolutions

| Image | Resolution | Description |
|:--|:--:|:--|
| ![Nano Banana Pro output](assets/nano_banana_pro_super_resolution.png) | **4096 × 4096 px** | Large-scale image generation output (`generated-image-2-6.png`) |
| ![Ground truth](assets/set5_baby_hr.png) | **512 × 512 px** | Set5 `baby.png` ground-truth HR image |
| ![Low resolution input](assets/set5_baby_lr.png) | **128 × 128 px** | Set5 `baby.png` bicubic ×4 LR input |

The Nano Banana Pro image is shown as a generative SR example. The Set5 pair is the
corresponding controlled bicubic ×4 reference used to make the task distinction concrete;
it is not presented as a pixel-aligned evaluation of the generative image.


## Reproducibility and attribution

- Use the [DG-PFT README](https://github.com/yj244-jyt/DG-PFT#readme) for installation,
  checkpoints, inference, evaluation, and dataset hashes for Yitian’s experiment.
- Use the [geometry-guided-sr README](https://github.com/kanghua0127/geometry-guided-sr#readme)
  for Kanghua’s model, data preparation, and real-world SR evaluation protocol.
- Code and assets remain under the licenses and attribution requirements of their respective
  upstream repositories. This overview repository links to those sources rather than
  duplicating their implementation or large training datasets.

## Authors

**Yitian Jin** · diffusion-guided Transformer and model-inductive-bias study<br>
**Kanghua Tang** · geometry-guided real-world SR study
