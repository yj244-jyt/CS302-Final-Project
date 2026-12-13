## Kanghua Tang · geometry-guided SR

Kanghua investigates whether explicit geometrical information can preserve the structural
shape of real-world images during reconstruction. Freezing the one-step Real-ISR diffusion
backbone **PiSA-SR** (CVPR'25, `SD 2.1-base`), this work introduces a decoupled two-stage
plug-in framework trained on `DIV2K` with online Real-ESRGAN-style realistic degradations:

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

→ **[Open the geometry-guided-sr experiment repository](https://github.com/kanghua0127/geometry-guided-sr)** · **[Pretrained Weights (`v1.0` Release)](https://github.com/kanghua0127/geometry-guided-sr/releases/tag/v1.0)** · **[Full Research Report](https://github.com/kanghua0127/geometry-guided-sr/blob/main/docs/research_report.md)**
