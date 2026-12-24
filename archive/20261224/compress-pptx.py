import zipfile
import os
import shutil
import tempfile
from pathlib import Path
from PIL import Image
import io


class PPTXCompressor:
    def __init__(self, pptx_path):
        self.pptx_path = pptx_path
        self.temp_dir = tempfile.mkdtemp()
        self.media_folder = None

    def extract_pptx(self):
        """Extract PPTX (which is just a ZIP file)"""
        print(f"Extracting {self.pptx_path}...")
        with zipfile.ZipFile(self.pptx_path, 'r') as zip_ref:
            zip_ref.extractall(self.temp_dir)

        # Find media folder
        self.media_folder = os.path.join(self.temp_dir, 'ppt', 'media')
        if not os.path.exists(self.media_folder):
            os.makedirs(self.media_folder, exist_ok=True)

        return self.temp_dir

    def compress_images(self, quality=85, max_size=None, max_dimension=512):
        """
        Compress images in the media folder

        Args:
            quality: JPEG/PNG quality (1-100)
            max_size: Maximum file size in bytes
            max_dimension: Maximum width/height in pixels
        """
        if not os.path.exists(self.media_folder):
            print("No media folder found")
            return

        image_extensions = {'.jpg', '.jpeg', '.png',
                            '.gif', '.bmp', '.tiff', '.wmf', '.emf'}
        compressed_count = 0
        saved_size = 0

        for root, dirs, files in os.walk(self.media_folder):
            for file in files:
                file_path = os.path.join(root, file)
                ext = os.path.splitext(file)[1].lower()

                if ext in image_extensions:
                    original_size = os.path.getsize(file_path)

                    try:
                        print(f'\tCompressing: {file_path} ...')
                        if ext in {'.jpg', '.jpeg'}:
                            # new_size = self._compress_jpeg(
                            #     file_path, quality, max_dimension)
                            pass
                        elif ext == '.png':
                            # new_size = self._compress_png(
                            #     file_path, quality, max_dimension)
                            pass
                        elif ext == '.gif':
                            # new_size = self._compress_gif(
                            #     file_path, max_dimension)
                            new_size = self._compress_gif(
                                file_path, 300)
                        else:
                            # Convert other formats to JPEG
                            # new_size = self._convert_to_jpeg(
                            #     file_path, quality, max_dimension)
                            pass

                        if new_size:
                            saved = original_size - new_size
                            saved_size += saved
                            compressed_count += 1
                            print(
                                f"  ✓ Compressed: {file} ({original_size/1024:.1f}KB → {new_size/1024:.1f}KB)")

                    except Exception as e:
                        print(f"  ✗ Failed to compress {file}: {str(e)}")

        print(f"\nCompressed {compressed_count} images")
        print(f"Total saved: {saved_size/1024:.1f}KB")

        return compressed_count

    def _compress_jpeg(self, file_path, quality, max_dimension):
        """Compress JPEG image"""
        with Image.open(file_path) as img:
            # Resize if needed
            if max_dimension and (img.width > max_dimension or img.height > max_dimension):
                img.thumbnail((max_dimension, max_dimension),
                              Image.Resampling.LANCZOS)

            # Save with compression
            img.save(file_path, 'JPEG', quality=quality, optimize=True)

        return os.path.getsize(file_path)

    def _compress_png(self, file_path, quality, max_dimension):
        """Compress PNG image"""
        with Image.open(file_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                # Create white background for transparency
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()
                                 [-1] if img.mode == 'RGBA' else None)
                img = background

            # Resize if needed
            if max_dimension and (img.width > max_dimension or img.height > max_dimension):
                img.thumbnail((max_dimension, max_dimension),
                              Image.Resampling.LANCZOS)

            # Save as JPEG for better compression
            jpeg_path = file_path.replace('.png', '.jpg')
            img.save(jpeg_path, 'JPEG', quality=quality, optimize=True)

            # Replace original
            os.remove(file_path)
            os.rename(jpeg_path, file_path)

        return os.path.getsize(file_path)

    def _compress_gif(self, file_path, max_dimension):
        """Compress GIF image"""
        with Image.open(file_path) as img:
            frames = []
            durations = []

            try:
                while True:
                    frame = img.copy()
                    if max_dimension and (frame.width > max_dimension or frame.height > max_dimension):
                        frame.thumbnail(
                            (max_dimension, max_dimension), Image.Resampling.LANCZOS)

                    # Reduce colors
                    if frame.mode != 'P':
                        frame = frame.convert(
                            'P', palette=Image.ADAPTIVE, colors=128)

                    frames.append(frame)
                    durations.append(img.info.get('duration', 100))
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
                    optimize=True
                )

        return os.path.getsize(file_path)

    def _convert_to_jpeg(self, file_path, quality, max_dimension):
        """Convert other formats to JPEG"""
        with Image.open(file_path) as img:
            # Convert to RGB
            if img.mode != 'RGB':
                img = img.convert('RGB')

            # Resize if needed
            if max_dimension and (img.width > max_dimension or img.height > max_dimension):
                img.thumbnail((max_dimension, max_dimension),
                              Image.Resampling.LANCZOS)

            # Save as JPEG
            jpeg_path = file_path + '.jpg'
            img.save(jpeg_path, 'JPEG', quality=quality, optimize=True)

            # Replace original
            os.remove(file_path)
            os.rename(jpeg_path, file_path)

        return os.path.getsize(file_path)

    def compress_videos(self, max_bitrate='500k', max_resolution='854x480'):
        """
        Compress videos in media folder using ffmpeg (optional)
        Requires ffmpeg installed
        """
        video_extensions = {'.mp4', '.avi', '.mov',
                            '.wmv', '.mpeg', '.mpg', '.mkv'}

        for root, dirs, files in os.walk(self.media_folder):
            for file in files:
                if os.path.splitext(file)[1].lower() in video_extensions:
                    file_path = os.path.join(root, file)
                    temp_path = file_path + '.temp.mp4'

                    try:
                        import subprocess
                        cmd = [
                            'ffmpeg', '-i', file_path,
                            '-vf', f'scale={max_resolution}',
                            '-b:v', max_bitrate,
                            '-y', temp_path
                        ]
                        subprocess.run(cmd, check=True, capture_output=True)

                        # Replace original
                        os.remove(file_path)
                        os.rename(temp_path, file_path)
                        print(f"  ✓ Compressed video: {file}")

                    except Exception as e:
                        print(f"  ✗ Failed to compress video {file}: {str(e)}")

    def repack_pptx(self, output_path=None):
        """Create new PPTX file from compressed contents"""
        if output_path is None:
            base, ext = os.path.splitext(self.pptx_path)
            output_path = f"{base}_compressed{ext}"

        print(f"\nCreating compressed PPTX: {output_path}")

        # Create new ZIP file (PPTX)
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zip_ref:
            for root, dirs, files in os.walk(self.temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.temp_dir)
                    zip_ref.write(file_path, arcname)

        # Show compression results
        original_size = os.path.getsize(self.pptx_path) / (1024 * 1024)
        new_size = os.path.getsize(output_path) / (1024 * 1024)
        reduction = (1 - new_size/original_size) * 100

        print(f"\n=== Compression Results ===")
        print(f"Original PPTX: {original_size:.2f} MB")
        print(f"Compressed PPTX: {new_size:.2f} MB")
        print(f"Size reduction: {reduction:.1f}%")

        return output_path

    def cleanup(self):
        """Remove temporary directory"""
        shutil.rmtree(self.temp_dir)
        print("Temporary files cleaned up")


# Simplified function for quick use


def compress_pptx_media(input_pptx, output_pptx=None, quality=85, max_dimension=1024):
    """
    Compress all media in a PPTX file

    Args:
        input_pptx: Path to input PPTX file
        output_pptx: Path to output PPTX file (optional)
        quality: Image quality (1-100)
        max_dimension: Maximum width/height in pixels
    """
    compressor = PPTXCompressor(input_pptx)

    try:
        # Extract
        compressor.extract_pptx()

        # Compress images
        compressor.compress_images(
            quality=quality, max_dimension=max_dimension)

        # Repack
        output = compressor.repack_pptx(output_pptx)

        return output

    finally:
        # Cleanup
        compressor.cleanup()

# Advanced usage with more options


def compress_pptx_advanced(input_pptx,
                           output_pptx=None,
                           image_quality=75,
                           max_image_dimension=800,
                           compress_videos=False,
                           remove_metadata=True):
    """
    Advanced PPTX compression with multiple options
    """
    compressor = PPTXCompressor(input_pptx)

    try:
        # Extract
        temp_dir = compressor.extract_pptx()

        # Compress images
        compressor.compress_images(
            quality=image_quality,
            max_dimension=max_image_dimension
        )

        # Optionally compress videos
        if compress_videos:
            compressor.compress_videos()

        # Optionally remove metadata from XML files
        if remove_metadata:
            compressor._cleanup_xml_files()

        # Repack
        output = compressor.repack_pptx(output_pptx)

        return output

    finally:
        compressor.cleanup()

# Add XML cleanup method to class


def _cleanup_xml_files(self):
    """Remove unnecessary metadata from XML files"""
    import re

    xml_files = []
    for root, dirs, files in os.walk(self.temp_dir):
        for file in files:
            if file.endswith('.xml'):
                xml_files.append(os.path.join(root, file))

    for xml_file in xml_files:
        try:
            with open(xml_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Remove comments
            content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

            # Remove extra whitespace
            content = re.sub(r'>\s+<', '><', content)

            with open(xml_file, 'w', encoding='utf-8') as f:
                f.write(content)
        except:
            pass


# Add method to class
PPTXCompressor._cleanup_xml_files = _cleanup_xml_files

# Usage examples
if __name__ == "__main__":
    # Simple usage
    input_file = Path('./项目答辩-何晖光-0228.pptx')

    if os.path.exists(input_file):
        # Basic compression
        output = compress_pptx_media(
            input_file,
            quality=70,  # Lower quality = smaller file
            max_dimension=1024  # Resize images larger than 1024px
        )

        # Advanced compression
        # output = compress_pptx_advanced(
        #     input_file,
        #     image_quality=65,
        #     max_image_dimension=800,
        #     compress_videos=False,
        #     remove_metadata=True
        # )

        print(f"\nCompressed file saved as: {output}")
    else:
        print(f"File {input_file} not found")
