#!/usr/bin/env python3
"""Add uniform text to sticker character images with a font file.

Usage:
    python3 add_text.py --src <bunny.webp> --text <text> --font <font.ttf> \
        --out <final.webp> [--size 320] [--y 1360] [--fill 242,118,155] [--stroke 20]

Defaults match the 团团 set (1600x1600 source, text centered at (800,1360)).
The same parameters must be used for every sticker in a set so the
font/size/color are identical. Never let the image model render the text.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont


def parse_color(s):
    return tuple(int(v) for v in s.split(','))


def main():
    p = argparse.ArgumentParser(description='Add uniform text to a sticker image')
    p.add_argument('--src', required=True, help='Source character image (no text)')
    p.add_argument('--text', required=True, help='Text to add')
    p.add_argument('--font', required=True, help='TTF font file (OFL, free for commercial use)')
    p.add_argument('--out', required=True, help='Output file (WEBP)')
    p.add_argument('--size', type=int, default=320, help='Font size (default 320)')
    p.add_argument('--y', type=int, default=1360, help='Text center Y (default 1360)')
    p.add_argument('--fill', default='242,118,155', help='Text fill RGB (default pink 242,118,155)')
    p.add_argument('--stroke', type=int, default=20, help='White stroke width (default 20)')
    p.add_argument('--quality', type=int, default=95, help='WEBP quality (default 95)')
    args = p.parse_args()

    img = Image.open(args.src).convert('RGB')
    w, _ = img.size
    font = ImageFont.truetype(args.font, args.size)
    d = ImageDraw.Draw(img)
    d.text((w // 2, args.y), args.text, font=font, fill=parse_color(args.fill),
           anchor='mm', stroke_width=args.stroke, stroke_fill=(255, 255, 255))
    img.save(args.out, 'WEBP', quality=args.quality)
    print(f'{args.out} saved ({args.text})')


if __name__ == '__main__':
    main()
