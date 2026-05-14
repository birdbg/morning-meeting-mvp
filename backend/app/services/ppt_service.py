from pptx import Presentation
from pptx.util import Inches, Pt
from app.core.config import PPT_DIR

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
