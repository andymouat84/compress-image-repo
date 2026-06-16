# compress_image.py

A command-line utility that compresses an image to just under 1MB, preserving the highest possible quality.

## Requirements

- Python 3.10+
- [Pillow](https://python-pillow.org/)

```bash
pip install Pillow
```

## Usage

```bash
# Output saved as <input>_compressed.jpg
python compress_image.py <input_image>

# Specify a custom output path
python compress_image.py <input_image> <output_image>
```

### Examples

```bash
python compress_image.py photo.jpg
python compress_image.py assets/banner.png output/banner_compressed.jpg
```

## How It Works

1. **Early exit** — if the image is already under 1MB, it is saved without modification.
2. **Quality binary search** — performs a binary search over JPEG quality values (10–95) to find the highest quality setting that keeps the file under 1MB.
3. **Dimension fallback** — if quality reduction alone cannot get the file small enough (e.g. very high-resolution images), the image is progressively scaled down by 10% increments until it fits.
4. **Format normalisation** — images with transparency (RGBA or palette mode) are automatically converted to RGB JPEG, as JPEG does not support an alpha channel.

## Output

The script prints a summary on completion:

```
Original size: 3,412.2 KB
Compressed size: 987.4 KB (quality=74)
Saved to: photo_compressed.jpg
```

## Limitations

- Output is always JPEG. PNG output is not currently supported.
- Transparency is lost during RGBA → RGB conversion.
- Extremely large images may see noticeable quality degradation if dimension scaling is triggered.