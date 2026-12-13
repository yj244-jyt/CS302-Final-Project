"""Render verified archived SR outputs on CPU. Requires Pillow and NumPy.

python scripts/render_dg_pft_comparison.py --run /path/to/joint_evaluation_50k
No inference, image enhancement, or model-specific display processing is performed.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CASES = [
    ('Set5', 'butterfly.png', (32, 128, 128, 224), 'Wing contours'),
    ('B100', '21077.png', (272, 48, 368, 144), 'Car edges and lettering'),
    ('Urban100', 'img_073.png', (592, 64, 688, 160), 'Dense repeated windows'),
    ('Urban100', 'img_055.png', (640, 448, 736, 544), 'Glass facade grid'),
    ('Urban100', 'img_099.png', (448, 256, 544, 352), 'Tower edges'),
]
MODELS = [
    ('gt', 'Ground truth'),
    ('B0_50K', 'PFT'),
    ('A_gamma025_scratch_50K', 'DG-PFT (Ours)'),
    ('reference', 'SinSR'),
    ('A_from_B0_25K_gamma025_50K', 'DG-PFT (25K + 25K)'),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def y_psnr(image, gt):
    # BasicSR's uint8 RGB -> float32 limited-range BT.601 Y, border 4.
    def y(im):
        rgb = np.asarray(im).astype(np.float32) / 255.
        value = (np.dot(rgb, [65.481, 128.553, 24.966]) + 16.) / 255.
        return value.astype(np.float32).astype(np.float64) * 255.
    error = y(image)[4:-4, 4:-4] - y(gt)[4:-4, 4:-4]
    return float(10 * np.log10(255. ** 2 / np.mean(error ** 2)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True, type=Path)
    parser.add_argument('--output', type=Path,
                        default=Path(__file__).resolve().parents[1] / 'assets/dg_pft')
    args = parser.parse_args()
    run, out = args.run.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    records = json.loads((run / 'per_image.json').read_text())
    lookup = {(r['dataset'], r['image'], r['model']): r for r in records}
    sources = {(r['dataset'], r['name']): r for r in
               json.loads((run / 'manifest.json').read_text())['records']}
    summary = json.loads((run / 'summary.json').read_text())
    fonts = {}
    for size in [19, 22, 25, 27, 34]:
        fonts[size] = ImageFont.truetype('DejaVuSans.ttf', size)
        fonts[size, 'bold'] = ImageFont.truetype('DejaVuSans-Bold.ttf', size)
    tile, gap, margin, row_h, top = 384, 26, 32, 478, 114
    width = margin * 2 + tile * 6 + gap * 5
    canvas = Image.new('RGB', (width, top + row_h * len(CASES) + 75), 'white')
    draw = ImageDraw.Draw(canvas)

    def centered(text, x, y, size=22, color='#263244', bold=False):
        font = fonts[size, 'bold'] if bold else fonts[size]
        assert draw.textlength(text, font=font) <= tile, text
        draw.text((x + (tile - draw.textlength(text, font=font)) / 2, y),
                  text, font=font, fill=color)

    title = 'Bicubic ×4 super-resolution · selected qualitative comparisons'
    draw.text((margin, 16), title, font=fonts[34, 'bold'], fill='#182437')
    titles = ['Full image (red box)'] + [name for _, name in MODELS]
    for col, name in enumerate(titles):
        color = '#007d63' if col == 3 else '#182437'
        centered(name, margin + col * (tile + gap), 73, 25, color, True)

    manifest = dict(
        source_run='A_gamma025_scratch_50k/joint_evaluation_50k',
        source_files={name: sha(run / name) for name in
                      ['manifest.json', 'per_image.json', 'summary.json']},
        script_sha256=sha(__file__),
        protocol='Archived EMA outputs; identical LR and SinSR v2 input hashes; '
                 'GT trimmed at bottom/right to LR x4. Full-image Y-PSNR, border 4. '
                 'All detail crops use identical 96x96 coordinates and nearest-neighbor x4.',
        selection='Five deliberately favorable examples, selected after inspecting archived '
                  'per-image PSNR/LPIPS gains and shared detail crops. Crops were screened '
                  'using local RGB squared-error improvement and visually inspected. '
                  'These examples are not a random sample or an aggregate benchmark.',
        checkpoints=summary['checkpoints'], cases=[])
    pixel_checks = []
    metrics = []
    for row, (dataset, name, box, subject) in enumerate(CASES):
        src = sources[dataset, name]
        for key in ['lr', 'gt', 'reference']:
            assert sha(run / 'inputs' / key / dataset / name) == src['hashes'][key]
        lr = Image.open(run / 'inputs/lr' / dataset / name)
        target_size = (lr.width * 4, lr.height * 4)
        gt_raw = Image.open(run / 'inputs/gt' / dataset / name).convert('RGB')
        assert 0 <= gt_raw.width - target_size[0] < 4
        assert 0 <= gt_raw.height - target_size[1] < 4
        gt = gt_raw.crop((0, 0, *target_size))
        assert 0 <= box[0] < box[2] <= gt.width and 0 <= box[1] < box[3] <= gt.height
        yy = top + row * row_h
        thumb = gt.copy()
        thumb.thumbnail((tile, tile), Image.Resampling.LANCZOS)
        xx = margin + (tile - thumb.width) // 2
        ty = yy + (tile - thumb.height) // 2
        canvas.paste(thumb, (xx, ty))
        scaled = (xx + box[0] * thumb.width / gt.width,
                  ty + box[1] * thumb.height / gt.height,
                  xx + box[2] * thumb.width / gt.width,
                  ty + box[3] * thumb.height / gt.height)
        draw.rectangle(scaled, outline='#ed364a', width=4)
        centered(f'{dataset} / {Path(name).stem}', margin, yy + tile + 10, 25, bold=True)
        centered(subject, margin, yy + tile + 44, 22)
        case = dict(dataset=dataset, image=name, crop_xyxy=list(box),
                    original_gt_size=list(gt_raw.size), aligned_size=list(target_size),
                    inputs={k: dict(path=f'inputs/{k}/{dataset}/{name}', sha256=src['hashes'][k])
                            for k in ['lr', 'gt', 'reference']}, panels=[])
        pft_psnr = lookup[dataset, name, 'B0_50K']['psnr']
        for col, (model, label) in enumerate(MODELS, 1):
            x = margin + col * (tile + gap)
            if model in ['gt', 'reference']:
                path = run / 'inputs' / model / dataset / name
                im = Image.open(path).convert('RGB')
                if model == 'gt':
                    im = gt
                archived = None
            else:
                archived = lookup[dataset, name, model]
                path = run / 'images' / model / dataset / name
                assert sha(path) == archived['output_sha256']
                for key in ['lr', 'gt', 'reference']:
                    assert archived[key + '_sha256'] == src['hashes'][key]
                im = Image.open(path).convert('RGB')
            assert im.size == target_size, (path, im.size, target_size)
            crop = im.crop(box).resize((tile, tile), Image.Resampling.NEAREST)
            canvas.paste(crop, (x, yy))
            pixel_checks.append(((x, yy, x + tile, yy + tile), crop))
            color = '#ed364a' if model == 'gt' else '#00866a' if col == 3 else '#657182'
            draw.rectangle((x - 2, yy - 2, x + tile + 1, yy + tile + 1), outline=color, width=2)
            panel = dict(model=model, label=label, source=str(path.relative_to(run)), sha256=sha(path))
            if model == 'gt':
                centered('96 × 96 HR crop · 4× zoom', x, yy + tile + 12, 22)
                centered('Same region for every model', x, yy + tile + 44, 19)
            else:
                psnr = y_psnr(im, gt)
                if archived:
                    assert abs(psnr - archived['psnr']) < 2e-5, (model, psnr, archived['psnr'])
                panel['full_image_y_psnr'] = psnr
                centered(f'Y-PSNR {psnr:.3f} dB', x, yy + tile + 10, 25,
                         '#007d63' if col == 3 else '#263244', col == 3)
                note = ('50K updates · EMA' if model == 'B0_50K' else
                        f'{psnr - pft_psnr:+.3f} dB vs PFT' if col == 3 else
                        'Frozen one-step reference' if model == 'reference' else '25K pretrain + 25K joint')
                centered(note, x, yy + tile + 44, 22, '#007d63' if col == 3 else '#526074')
                metrics.append(dict(dataset=dataset, image=name, model=label, y_psnr=psnr))
            case['panels'].append(panel)
        manifest['cases'].append(case)
        print(f'Verified {dataset}/{name}', flush=True)
    footer_y = top + row_h * len(CASES)
    draw.text((margin, footer_y), 'Selected favorable cases; full-image metrics, not crop metrics. '
              'All model detail panels use identical nearest-neighbor scaling.',
              font=fonts[22], fill='#526074')
    draw.text((margin, footer_y + 33), 'PFT / DG-PFT: released 50K EMA checkpoints. '
              'The 25K + 25K column is the initialization ablation. No sharpening or retouching.',
              font=fonts[22], fill='#526074')
    image_path = out / 'dg_pft_visual_compare.png'
    canvas.save(image_path, optimize=True, dpi=(300, 300))
    with Image.open(image_path) as saved:
        for box, crop in pixel_checks:
            assert np.array_equal(np.asarray(saved.crop(box)), np.asarray(crop))
    manifest['pixel_identity_verified'] = True
    manifest['figure'] = dict(file=image_path.name, sha256=sha(image_path), size=list(canvas.size))
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    with (out / 'selected_metrics.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=list(metrics[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(metrics)
    print(f'Saved {image_path} ({canvas.width} × {canvas.height}); all 25 crop panels pixel-verified.')


if __name__ == '__main__':
    main()
