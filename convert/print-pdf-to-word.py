# %%
from PIL import Image
from pathlib import Path
from docx import Document
from docx.shared import Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from tqdm.auto import tqdm

import io
import os
import pymupdf


# %%
def pdf_to_word(pdf_path, word_path, dpi=150, page_width_cm=16.0):
    """
    将PDF每页截图并插入Word文档

    :param pdf_path: 输入PDF路径
    :param word_path: 输出Word路径
    :param dpi: 截图分辨率(默认150，越高越清晰但文件越大)
    :param page_width_cm: 图片在Word中的宽度(厘米)
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"找不到PDF文件: {pdf_path}")

    doc = pymupdf.open(pdf_path)
    word_doc = Document()

    # 设置页边距(可选)
    for section in word_doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    # 缩放比例: dpi / 72 (PDF默认72dpi)
    # zoom = dpi / 72
    # zoom = dpi / 144
    zoom = 1
    matrix = pymupdf.Matrix(zoom, zoom)

    total = len(doc)
    for i, page in tqdm(enumerate(doc), total=total):
        # 渲染页面为图片
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        img_bytes = pix.tobytes("png")

        # 把第一页内容放到文档开头，之后每页前加一个分页符
        if i == 0:
            paragraph = (
                word_doc.paragraphs[0]
                if word_doc.paragraphs
                else word_doc.add_paragraph()
            )
        else:
            # word_doc.add_page_break()
            paragraph = word_doc.add_paragraph()

        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run()

        # 用BytesIO避免落地临时文件
        img_stream = io.BytesIO(img_bytes)
        run.add_picture(img_stream, width=Cm(page_width_cm))

        tqdm.write(f"Page {i+1} | {total}")

    word_doc.save(word_path)
    doc.close()
    print(f"\nPDF file:{word_path}")


# %%
if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser(
        "Convert pdf to word. Print pdf to word page by page, actually."
    )
    parser.add_argument("-f", "--file", required=True, help="The pdf file to convert")
    parser.add_argument(
        "-d",
        "--dir",
        required=False,
        action="store_true",
        help="Whether using the dir mode, if true, the file is considered as a dir. All the .pdf files are converted.",
    )

    opt = parser.parse_args()
    print(opt)

    if opt.dir:
        for pdf_path in [e for e in Path(opt.file).glob("*.pdf") if e.is_file()]:
            out_path = pdf_path.with_suffix(".docx")

            pdf_to_word(
                pdf_path=pdf_path,  # 改成你的PDF路径
                word_path=out_path,  # 输出Word路径
                dpi=150,  # 分辨率，可调高到200-300提升清晰度
                page_width_cm=16.0,  # 图片宽度
            )
    else:
        pdf_path = Path(opt.file)
        out_path = pdf_path.with_suffix(".docx")

        pdf_to_word(
            pdf_path=pdf_path,  # 改成你的PDF路径
            word_path=out_path,  # 输出Word路径
            dpi=150,  # 分辨率，可调高到200-300提升清晰度
            page_width_cm=16.0,  # 图片宽度
        )

# %%
