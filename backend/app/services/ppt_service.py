from pptx import Presentation
from pptx.util import Inches, Pt
from app.core.config import PPT_DIR
from PIL import Image, ImageDraw, ImageFont
import io
import base64
from pathlib import Path

def render_slide_to_image(slide_data: dict, slide_index: int, meeting_id: int = 1) -> str:
    """Render a slide to an image and return the URL"""
    # Create output directory
    output_dir = Path(__file__).parent.parent / 'storage' / 'ppt_slides'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Image dimensions (16:9 aspect ratio)
    img_width = 1280
    img_height = 720
    
    # Create image with gradient background
    img = Image.new('RGB', (img_width, img_height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Draw header bar
    draw.rectangle([(0, 0), (img_width, 80)], fill=(0, 102, 204))
    
    # Try to use a system font, fallback to default
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/STHeiti Light.ttc", 36)
        content_font = ImageFont.truetype("/System/Library/Fonts/STHeiti Light.ttc", 20)
    except:
        try:
            title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
            content_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
        except:
            title_font = ImageFont.load_default()
            content_font = ImageFont.load_default()
    
    # Draw page number
    page_text = f"第 {slide_index + 1} 页"
    draw.text((30, 25), page_text, font=title_font, fill=(255, 255, 255))
    
    # Draw title
    title = slide_data.get('title', f'Slide {slide_index + 1}')
    draw.text((30, 100), title, font=title_font, fill=(51, 51, 51))
    
    # Draw content
    content = slide_data.get('content', '')
    if content:
        # Split content into lines and draw
        lines = content.split('\n')
        y_pos = 160
        for line in lines:
            if line.strip():
                # Wrap long lines
                words = line.split()
                current_line = ""
                max_width = img_width - 60
                
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    # Simple width estimation
                    if len(test_line) * 12 < max_width:
                        current_line = test_line
                    else:
                        if current_line:
                            draw.text((30, y_pos), current_line, font=content_font, fill=(102, 102, 102))
                            y_pos += 35
                        current_line = word
                
                if current_line:
                    draw.text((30, y_pos), current_line, font=content_font, fill=(102, 102, 102))
                    y_pos += 35
                
                if y_pos > img_height - 100:
                    break
    
    # Save image
    filename = f"meeting_{meeting_id}_slide_{slide_index}.png"
    filepath = output_dir / filename
    img.save(filepath, 'PNG')
    
    return f"/storage/ppt_slides/{filename}"


def generate_ppt_images(meeting_id: int, slides: list) -> list:
    """Generate preview images for all slides in a meeting"""
    image_urls = []
    for idx, slide in enumerate(slides):
        url = render_slide_to_image(slide, idx, meeting_id)
        image_urls.append(url)
    return image_urls

def generate_ppt(meeting: dict) -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = meeting['title']
    slide.placeholders[1].text = f"日期：{meeting['date']}\n智能生成早会材料"
    for item in meeting['slides']:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = item['title']
        tf = slide.placeholders[1].text_frame
        tf.clear()
        for line in item['content'].split('\n'):
            p = tf.add_paragraph()
            p.text = line
            p.font.size = Pt(24)
    file_name = f"meeting_{meeting['id']}.pptx"
    file_path = PPT_DIR / file_name
    prs.save(file_path)
    return f"/storage/ppt/{file_name}"
