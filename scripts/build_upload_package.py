#!/usr/bin/env python3
"""Build a WeChat sticker upload package from finished finals.

Usage:
    python3 build_upload_package.py --pack-dir <dir with <pack>-final-<slug>.webp> \
        --order laugh,angry,shy,love,speechless,thanks,goodnight,cheer,question,shocked,reject,eating,sleepy,like,crying,bye \
        --labels 哈哈哈,生气,害羞,比心,无语,谢谢,晚安,加油,疑问,震惊,拒绝,干饭,好困,点赞,呜呜,再见 \
        --cover <cover-fullbody.webp> --icon <icon-headshot.webp> \
        --banner <banner-750x400.jpg> --out <pack>-upload.zip

What it does:
- 16 (or 8/24) mains 240x240 PNG, transparent background (flood-fill white),
  numbered 01..NN in album order, in upload/stickers-240/
- 16 thumbnails 120x120 PNG, same names, in upload/thumbnails-120/
- cover 240x240 transparent PNG, icon 50x50 transparent PNG
  (icon is cropped to the head region before flood-fill)
- copies the banner (750x400) as-is
- writes README.txt and zips everything as <pack>-upload.zip

The flood-fill removes the connected white background (including the white
sticker cut border, which is connected to the background). That is correct:
the platform requires transparent backgrounds with NO white outline on
cover/icon, and transparent mains.
"""
import argparse
import os
import shutil
import zipfile
from PIL import Image, ImageDraw
import numpy as np


def to_transparent(img, thresh=25):
    img = img.convert('RGBA')
    rgb = img.convert('RGB')
    w, h = rgb.size
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        try:
            ImageDraw.floodfill(rgb, seed, (255, 0, 255), thresh=thresh)
        except Exception:
            pass
    arr = np.array(rgb)
    mask = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255)
    rgba = np.array(img)
    rgba[mask, 3] = 0
    return Image.fromarray(rgba, 'RGBA')


def main():
    p = argparse.ArgumentParser(description='Build WeChat sticker upload package')
    p.add_argument('--pack-dir', required=True, help='Directory with <pack>-final-<slug>.webp files')
    p.add_argument('--pack', required=True, help='Pack name prefix, e.g. tuantuan')
    p.add_argument('--order', required=True, help='Comma-separated slugs in album order')
    p.add_argument('--labels', required=True, help='Comma-separated labels matching --order')
    p.add_argument('--cover', required=True, help='Cover source (full-body, no text)')
    p.add_argument('--icon', required=True, help='Icon source (headshot, no text)')
    p.add_argument('--icon-crop', default='120,40,1480,1400',
                   help='Head crop box x0,y0,x1,y1 for the icon (default 120,40,1480,1400)')
    p.add_argument('--banner', required=True, help='Detail banner 750x400 jpg')
    p.add_argument('--out', required=True, help='Output zip path')
    args = p.parse_args()

    order = args.order.split(',')
    labels = args.labels.split(',')
    assert len(order) == len(labels), 'order and labels must have the same length'
    up = os.path.join(args.pack_dir, 'upload')
    shutil.rmtree(up, ignore_errors=True)
    os.makedirs(os.path.join(up, 'stickers-240'))
    os.makedirs(os.path.join(up, 'thumbnails-120'))

    for i, (slug, label) in enumerate(zip(order, labels), 1):
        src = os.path.join(args.pack_dir, f'{args.pack}-final-{slug}.webp')
        t = to_transparent(Image.open(src))
        t.resize((240, 240), Image.LANCZOS).save(os.path.join(up, 'stickers-240', f'{i:02d}.png'))
        t.resize((120, 120), Image.LANCZOS).save(os.path.join(up, 'thumbnails-120', f'{i:02d}.png'))
        print(f'{i:02d} {label} ({slug}) done')

    cover = to_transparent(Image.open(args.cover)).resize((240, 240), Image.LANCZOS)
    cover.save(os.path.join(up, 'cover-240-transparent.png'))
    print('cover saved')

    x0, y0, x1, y1 = (int(v) for v in args.icon_crop.split(','))
    icon = to_transparent(Image.open(args.icon).crop((x0, y0, x1, y1))).resize((50, 50), Image.LANCZOS)
    icon.save(os.path.join(up, 'icon-50-transparent.png'))
    print('icon saved')

    shutil.copy(args.banner, os.path.join(up, 'banner-750x400.jpg'))
    print('banner copied')

    with open(os.path.join(up, 'README.txt'), 'w', encoding='utf-8') as f:
        f.write(f'{args.pack} upload package\n')
        f.write('Order: ' + ', '.join(f'{i:02d} {lb}' for i, lb in enumerate(labels, 1)) + '\n')
        f.write('Upload mains + thumbnails (matching names auto-pair), cover, icon, banner.\n')

    zip_path = args.out
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(up):
            for fn in files:
                fp = os.path.join(root, fn)
                z.write(fp, os.path.relpath(fp, args.pack_dir))
    print(f'{zip_path} built ({os.path.getsize(zip_path)} bytes)')


if __name__ == '__main__':
    main()
