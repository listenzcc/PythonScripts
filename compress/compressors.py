import os
import subprocess
from PIL import Image


class ImageCompressor:
    def compress_jpeg(self, file_path, quality, max_dimension):
        """Compress JPEG image"""
        with Image.open(file_path) as img:
            # Resize if needed
            if max_dimension and (
                img.width > max_dimension or img.height > max_dimension
            ):
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

            # Save with compression
            img.save(file_path, "JPEG", quality=quality, optimize=True)

        return os.path.getsize(file_path)

    def compress_png(self, file_path, quality, max_dimension):
        """Compress PNG image"""
        with Image.open(file_path) as img:
            # Convert to RGB if necessary
            if img.mode in ("RGBA", "LA", "P"):
                # Create white background for transparency
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                background.paste(
                    img, mask=img.split()[-1] if img.mode == "RGBA" else None
                )
                img = background

            # Resize if needed
            if max_dimension and (
                img.width > max_dimension or img.height > max_dimension
            ):
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

            # Save as JPEG for better compression
            jpeg_path = file_path.replace(".png", ".jpg")
            img.save(jpeg_path, "JPEG", quality=quality, optimize=True)

            # Replace original
            os.remove(file_path)
            os.rename(jpeg_path, file_path)

        return os.path.getsize(file_path)

    def compress_gif(self, file_path, max_dimension):
        """Compress GIF image"""
        with Image.open(file_path) as img:
            frames = []
            durations = []

            try:
                while True:
                    frame = img.copy()
                    if max_dimension and (
                        frame.width > max_dimension or frame.height > max_dimension
                    ):
                        frame.thumbnail(
                            (max_dimension, max_dimension), Image.Resampling.LANCZOS
                        )

                    # Reduce colors
                    if frame.mode != "P":
                        frame = frame.convert("P", palette=Image.ADAPTIVE, colors=128)

                    frames.append(frame)
                    durations.append(img.info.get("duration", 100))
                    img.seek(img.tell() + 1)
            except EOFError:
                pass

            if frames:
                frames[0].save(
                    file_path,
                    save_all=True,
                    append_images=frames[1:],
                    duration=durations,
                    loop=0,
                    optimize=True,
                )

        return os.path.getsize(file_path)

    def convert_to_jpeg(self, file_path, quality, max_dimension):
        """Convert other formats to JPEG"""
        with Image.open(file_path) as img:
            # Convert to RGB
            if img.mode != "RGB":
                img = img.convert("RGB")

            # Resize if needed
            if max_dimension and (
                img.width > max_dimension or img.height > max_dimension
            ):
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

            # Save as JPEG
            jpeg_path = file_path + ".jpg"
            img.save(jpeg_path, "JPEG", quality=quality, optimize=True)

            # Replace original
            os.remove(file_path)
            os.rename(jpeg_path, file_path)

        return os.path.getsize(file_path)


class VideoCompressor:
    def compress_with_ffmpeg(
        self, file_path, max_bitrate="500k", max_resolution="854x480"
    ):
        temp_path = file_path + ".temp.mp4"

        cmd = [
            "ffmpeg",
            "-i",
            file_path,
            "-vf",
            f"scale={max_resolution}",
            "-b:v",
            max_bitrate,
            "-y",
            temp_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)

        # Replace original
        os.remove(file_path)
        os.rename(temp_path, file_path)

        return
