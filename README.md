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

The repository root also provides two quick entry points: [DG-PFT.md](DG-PFT.md) for
Yitian's experiment and [geometry-guided-sr.md](geometry-guided-sr.md) for Kanghua's
experiment. Each page links directly to its third-party GitHub repository.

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

## Kanghua Tang · geometry-guided SR

Kanghua investigates whether explicit geometrical information can preserve the structural
shape of real-world images during reconstruction. The geometry-guided approach is designed
to improve perceptual structure and reduce unsupported visual hallucination when the input
degradation is unknown.

→ **[Open the geometry-guided-sr experiment repository](https://github.com/kanghua0127/geometry-guided-sr)**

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
