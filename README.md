# Sticker Maker

Small Python tools for making original sticker packs for WeChat (or any chat platform) from scratch.

## Why this exists

AI image models render text inconsistently — size, weight and shade drift on every redraw, and similar characters get garbled. The reliable workflow is: the model draws the character **without** text, and the text is composited afterwards in code with a single font file, so every sticker in the set has identical font, size, color and stroke.

## Tools

### `scripts/add_text.py`

Add uniform text to a sticker character image using a TTF font file.

```bash
python3 scripts/add_text.py --src bunny.webp --text "哈哈哈" \
  --font ZCOOLKuaiLe-Regular.ttf --out final.webp
```

Options: `--size` (default 320), `--y` (text center Y, default 1360), `--fill` (RGB, default pink 242,118,155), `--stroke` (white stroke width, default 20), `--quality` (WEBP quality, default 95). Defaults match a 1600x1600 source with text centered at (800, 1360). Use the same parameters for every sticker in a set.

### `scripts/build_upload_package.py`

Build a WeChat sticker upload package from finished sticker images.

```bash
python3 scripts/build_upload_package.py --pack-dir ./tuantuan --pack tuantuan \
  --order laugh,angry,shy --labels 哈哈哈,生气,害羞 \
  --cover cover.webp --icon icon.webp --banner banner-750x400.jpg \
  --out tuantuan-upload.zip
```

Produces `upload/` with:

- `stickers-240/01.png` … — main images 240x240 PNG, transparent background (white flood-filled to transparent), numbered in album order
- `thumbnails-120/01.png` … — thumbnails 120x120 PNG, same names (the platform auto-pairs them)
- `cover-240-transparent.png` (240x240), `icon-50-transparent.png` (50x50, head crop)
- `banner-750x400.jpg` copied as-is, plus a `README.txt`

Then zips everything as `<pack>-upload.zip`.

## Requirements

Python 3, Pillow, numpy.

```bash
pip install pillow numpy
```

## Fonts

Use any SIL OFL font (free for commercial use). For Chinese stickers, ZCOOL KuaiLe （站酷快乐体） works well — round and playful. Always verify the font covers every character in your set before compositing (a missing glyph silently breaks a sticker).
