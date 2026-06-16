import sys
from pathlib import Path
from PIL import Image
import io

TARGET_SIZE_BYTES = 1 * 1024 * 1024  # 1MB


def compress_image(input_path: str, output_path: str | None = None) -> Path:
    input_path = Path(input_path)

    if not input_path.exists():
        raise FileNotFoundError(f"Image not found: {input_path}")

    # Default output path: <name>_compressed.<ext>
    if output_path is None:
        output_path = input_path.with_stem(input_path.stem + "_compressed")
    output_path = Path(output_path)

    img = Image.open(input_path)

    # Convert to RGB if necessary (e.g. PNG with transparency)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
        output_path = output_path.with_suffix(".jpg")

    original_size = input_path.stat().st_size
    print(f"Original size: {original_size / 1024:.1f} KB")

    if original_size < TARGET_SIZE_BYTES:
        print("Image is already under 1MB — no compression needed.")
        img.save(output_path)
        return output_path

    # Binary search over JPEG quality to find the sweet spot
    lo, hi = 10, 95
    best_quality = lo
    best_data = None

    while lo <= hi:
        mid = (lo + hi) // 2
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=mid, optimize=True)
        size = buffer.tell()

        if size < TARGET_SIZE_BYTES:
            best_quality = mid
            best_data = buffer.getvalue()
            lo = mid + 1  # Try higher quality (larger file, still under limit)
        else:
            hi = mid - 1  # Too large, reduce quality

    if best_data is None:
        # Even quality=10 is over 1MB — scale down the dimensions too
        print("Quality reduction alone insufficient — resizing dimensions...")
        scale = 0.9
        while True:
            new_size = (int(img.width * scale), int(img.height * scale))
            resized = img.resize(new_size, Image.LANCZOS)
            buffer = io.BytesIO()
            resized.save(buffer, format="JPEG", quality=10, optimize=True)
            if buffer.tell() < TARGET_SIZE_BYTES:
                best_data = buffer.getvalue()
                break
            scale -= 0.1
            if scale < 0.1:
                raise RuntimeError("Cannot compress image to under 1MB.")

    output_path.write_bytes(best_data)
    final_size = len(best_data)
    print(f"Compressed size: {final_size / 1024:.1f} KB (quality={best_quality})")
    print(f"Saved to: {output_path}")

    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python compress_image.py <input_image> [output_image]")
        sys.exit(1)

    input_arg = sys.argv[1]
    output_arg = sys.argv[2] if len(sys.argv) > 2 else None
    compress_image(input_arg, output_arg)