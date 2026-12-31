from pathlib import Path
from PIL import Image

IMAGE_EXTENSIONS = {
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    # ".webp",
}


def image_to_webp(image_path, webp_path, quality=80):
    """
    Convert one image to WebP.

    :param image_path: Input image path
    :param webp_path: Output WebP path
    :param quality: WebP quality from 0 to 100
    """
    image_path = Path(image_path)
    webp_path = Path(webp_path)

    if not image_path.is_file():
        raise FileNotFoundError(f"Cannot find image file: {image_path}")
    if not 0 <= quality <= 100:
        raise ValueError("WebP quality must be between 0 and 100")
    if image_path.resolve() == webp_path.resolve():
        print(f"Already WebP: {image_path}")
        return

    with Image.open(image_path) as image:
        image.load()
        has_alpha = (
            "A" in image.getbands() or image.info.get("transparency") is not None
        )
        converted = image.convert("RGBA" if has_alpha else "RGB")
        converted.save(webp_path, format="WEBP", quality=quality)

    print(f"Image file: {webp_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Convert one image, or all images in a directory, to WebP."
    )
    parser.add_argument(
        "-f", "--file", required=True, help="Input image file or directory"
    )
    parser.add_argument(
        "-d",
        "--dir",
        action="store_true",
        help="Treat --file as a directory and convert every supported image",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        default=80,
        help="WebP quality from 0 to 100 (default: 80)",
    )
    opt = parser.parse_args()

    if opt.dir:
        input_dir = Path(opt.file)
        if not input_dir.is_dir():
            raise NotADirectoryError(f"Cannot find directory: {input_dir}")
        image_paths = sorted(
            path
            for path in input_dir.iterdir()
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        )
        for image_path in image_paths:
            image_to_webp(
                image_path=image_path,
                webp_path=image_path.with_suffix(".webp"),
                quality=opt.quality,
            )
    else:
        image_path = Path(opt.file)
        image_to_webp(
            image_path=image_path,
            webp_path=image_path.with_suffix(".webp"),
            quality=opt.quality,
        )
