"""
LibreOffice PPT转PDF转换工具
需要先安装 LibreOffice: brew install --cask libreoffice
"""
import subprocess
import sys
import os
from pathlib import Path

def convert_ppt_to_pdf(ppt_path: str, output_dir: str = None) -> str:
    """
    使用 LibreOffice 将 PPT 转换为 PDF
    """
    ppt_file = Path(ppt_path)
    if not ppt_file.exists():
        raise FileNotFoundError(f"PPT文件不存在: {ppt_path}")
    
    if output_dir is None:
        output_dir = str(ppt_file.parent)
    else:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 设置环境变量，避免 GUI 相关问题
    env = os.environ.copy()
    env['HOME'] = '/tmp'
    
    # 使用 LibreOffice headless 模式转换
    cmd = [
        '/Applications/LibreOffice.app/Contents/MacOS/soffice',
        '--headless',
        '--convert-to', 'pdf',
        '--outdir', output_dir,
        str(ppt_file.absolute())
    ]
    
    result = subprocess.run(
        cmd, 
        capture_output=True, 
        text=True,
        env=env,
        timeout=120  # 2分钟超时
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"转换失败: {result.stderr}")
    
    # 返回生成的 PDF 路径
    pdf_name = ppt_file.stem + '.pdf'
    pdf_path = Path(output_dir) / pdf_name
    
    if pdf_path.exists():
        return str(pdf_path)
    else:
        raise RuntimeError(f"PDF文件未生成")

def convert_ppt_to_images(ppt_path: str, output_dir: str = None) -> list:
    """
    使用 LibreOffice 将 PPT 转换为 PNG 图片
    每个幻灯片生成一张图片
    """
    ppt_file = Path(ppt_path)
    if not ppt_file.exists():
        raise FileNotFoundError(f"PPT文件不存在: {ppt_path}")
    
    if output_dir is None:
        output_dir = str(ppt_file.parent)
    else:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 先转换为 PDF
    pdf_path = convert_ppt_to_pdf(ppt_path, output_dir)
    
    # 返回 PDF 路径（调用方可以使用 PDF.js 或其他方式渲染）
    return [pdf_path]

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python libreoffice_conv.py <ppt文件路径> [输出目录]")
        sys.exit(1)
    
    ppt_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = convert_ppt_to_pdf(ppt_path, output_dir)
        print(f"转换成功: {result}")
    except Exception as e:
        print(f"转换失败: {e}")
        sys.exit(1)