"""
File: compress-office-x.py
Author: Chuncheng Zhang
Date: 2026-12-24
Copyright & Email: chuncheng.zhang@ia.ac.cn

Purpose:
    Compress office files.
    Compress the media: images, videos, ...


Functions:
    1. Requirements and constants
    2. Function and class
    3. Play ground
    4. Pending
    5. Pending
"""

# %% ---- 2026-12-24 ------------------------
# Requirements and constants
import os
import shutil
import zipfile
import tempfile

from PIL import Image
from pathlib import Path
from compressors import ImageCompressor, VideoCompressor

# -------------------------------------------
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".wmv", ".mpeg", ".mpg", ".mkv"}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".wmf", ".emf"}

IC = ImageCompressor()
VC = VideoCompressor()


# %% ---- 2026-12-24 ------------------------
# Function and class
class OfficeCompressor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.temp_dir = tempfile.mkdtemp()
        self.media_folder = None

    def extract_office(self):
        """Extract OFFICE (which is just a ZIP file)"""
        print(f"Extracting {self.file_path}...")
        with zipfile.ZipFile(self.file_path, "r") as zip_ref:
            zip_ref.extractall(self.temp_dir)

        # Find media folder
        ext = os.path.splitext(self.file_path)[1].lower()

        media_parent_name = {".docx": "word", ".pptx": "ppt"}[ext]

        self.media_folder = os.path.join(self.temp_dir, media_parent_name, "media")
        if not os.path.exists(self.media_folder):
            os.makedirs(self.media_folder, exist_ok=True)

        return self.temp_dir

    def compress_images(self, quality=85, max_dimension=512):
        """
        Compress images in the media folder

        Args:
            quality: JPEG/PNG quality (1-100)
            max_dimension: Maximum width/height in pixels
        """
        if not os.path.exists(self.media_folder):
            print("No media folder found")
            return

        print(f"\n---- Compressing images ----")

        compressed_count = 0
        saved_size = 0

        for root, dirs, files in os.walk(self.media_folder):
            for file in files:
                file_path = os.path.join(root, file)
                ext = os.path.splitext(file)[1].lower()

                if ext in IMAGE_EXTENSIONS:
                    original_size = os.path.getsize(file_path)

                    try:
                        print(f"\tCompressing: {file_path} ...")
                        if ext in {".jpg", ".jpeg"}:
                            new_size = IC.compress_jpeg(
                                file_path, quality, max_dimension
                            )
                            pass
                        elif ext == ".png":
                            new_size = IC.compress_png(
                                file_path, quality, max_dimension
                            )
                            pass
                        elif ext == ".gif":
                            new_size = IC.compress_gif(file_path, 300)
                        else:
                            # Convert other formats to JPEG
                            # and compress
                            new_size = IC.convert_to_jpeg(
                                file_path, quality, max_dimension
                            )
                            pass

                        if new_size:
                            saved = original_size - new_size
                            saved_size += saved
                            compressed_count += 1
                            print(
                                f"  ✓ Compressed: {file} ({original_size/1024:.1f}KB → {new_size/1024:.1f}KB)"
                            )

                    except Exception as e:
                        print(f"  ✗ Failed to compress {file}: {str(e)}")
                        raise e

        print(f"Compressed {compressed_count} images")
        print(f"Total saved: {saved_size/1024:.1f}KB")

        return compressed_count

    def compress_videos(self, max_bitrate="500k", max_resolution="854x480"):
        """
        Compress videos in media folder using ffmpeg (optional)
        Requires ffmpeg installed
        """
        if not os.path.exists(self.media_folder):
            print("No media folder found")
            return

        print(f"\n---- Compressing videos ----")

        compressed_count = 0
        saved_size = 0

        for root, dirs, files in os.walk(self.media_folder):
            for file in files:
                if os.path.splitext(file)[1].lower() in VIDEO_EXTENSIONS:
                    file_path = os.path.join(root, file)
                    original_size = os.path.getsize(file_path)

                    try:
                        VC.compress_with_ffmpeg(file_path, max_bitrate, max_resolution)
                        print(f"  ✓ Compressed video: {file}")
                    except Exception as e:
                        print(f"  ✗ Failed to compress video {file}: {str(e)}")
                        continue

                    new_size = os.path.getsize(file_path)
                    saved_size += original_size - new_size
                    compressed_count += 1

        print(f"Compressed {compressed_count} videos")
        print(f"Total saved: {saved_size/1024:.1f}KB")

        return compressed_count

    def repack_office(self, output_path=None):
        """Create new OFFICE file from compressed contents"""
        if output_path is None:
            base, ext = os.path.splitext(self.file_path)
            output_path = f"{base}.compressed{ext}"

        print(f"\nCreating compressed OFFICE: {output_path}")

        # Create new ZIP file (OFFICE)
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zip_ref:
            for root, dirs, files in os.walk(self.temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.temp_dir)
                    zip_ref.write(file_path, arcname)

        # Show compression results
        original_size = os.path.getsize(self.file_path) / (1024 * 1024)
        new_size = os.path.getsize(output_path) / (1024 * 1024)
        reduction = (1 - new_size / original_size) * 100

        print(f"\n---- Compression Results ----")
        print(f"Original OFFICE: {original_size:.2f} MB")
        print(f"Compressed OFFICE: {new_size:.2f} MB")
        print(f"Size reduction: {reduction:.1f}%")

        return output_path

    def cleanup(self):
        """Remove temporary directory"""
        shutil.rmtree(self.temp_dir)
        print("Temporary files cleaned up")

    def cleanup_xml_files(self):
        """Remove unnecessary metadata from XML files"""
        import re

        xml_files = []
        for root, dirs, files in os.walk(self.temp_dir):
            for file in files:
                if file.endswith(".xml"):
                    xml_files.append(os.path.join(root, file))

        for xml_file in xml_files:
            try:
                with open(xml_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Remove comments
                content = re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)

                # Remove extra whitespace
                content = re.sub(r">\s+<", "><", content)

                with open(xml_file, "w", encoding="utf-8") as f:
                    f.write(content)
            except:
                pass


# Simplified function for quick use


def compress_office_medias(src, dst=None, quality=85, max_dimension=1024):
    """
    Compress all media in a office file

    Args:
        src: Path to input OFFICE file
        dst: Path to output OFFICE file (optional)
        quality: Image quality (1-100)
        max_dimension: Maximum width/height in pixels
    """
    compressor = OfficeCompressor(src)

    try:
        # Extract
        compressor.extract_office()

        # Compress images
        compressor.compress_images(quality=quality, max_dimension=max_dimension)

        compressor.compress_videos()

        # Repack
        output = compressor.repack_office(dst)

        return output

    finally:
        # Cleanup
        compressor.cleanup()


# Advanced usage with more options
def compress_office_medias_advanced(
    src,
    dst=None,
    image_quality=75,
    max_image_dimension=800,
    compress_videos=False,
    remove_metadata=True,
):
    """
    Advanced compression with multiple options
    """
    compressor = OfficeCompressor(src)

    try:
        # Extract
        temp_dir = compressor.extract_office()

        # Compress images
        compressor.compress_images(
            quality=image_quality, max_dimension=max_image_dimension
        )

        # Optionally compress videos
        if compress_videos:
            compressor.compress_videos()

        # Optionally remove metadata from XML files
        if remove_metadata:
            compressor.cleanup_xml_files()

        # Repack
        output = compressor.repack_office(dst)

        return output

    finally:
        compressor.cleanup()


# %% ---- 2026-12-24 ------------------------
# Play ground
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser("Compress Office .docx, .pptx file")
    parser.add_argument("-f", "--file", required=True, help="File path to compress")

    opt = parser.parse_args()
    print(opt)

    input_path = Path(opt.file)

    if os.path.exists(input_path):
        # Basic compression
        output = compress_office_medias(
            input_path,
            quality=70,  # Lower quality = smaller file
            max_dimension=1024,  # Resize images larger than 1024px
        )

        print(f"Compressed file saved as: {output}")
    else:
        print(f"File {input_path} not found")

    exit(0)


# %% ---- 2026-12-24 ------------------------
# Pending


# %% ---- 2026-12-24 ------------------------
# Pending
