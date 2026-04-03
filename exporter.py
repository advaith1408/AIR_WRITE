import cv2
import os
from pptx import Presentation
from pptx.util import Inches, Pt
import datetime

class Exporter:
    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def export_image(self, canvas_img):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self.output_dir, f"air_write_{timestamp}.png")
        cv2.imwrite(filepath, canvas_img)
        print(f"Image saved to {filepath}")
        return filepath

    def export_ppt(self, text, image_path):
        prs = Presentation()
        slide_layout = prs.slide_layouts[1] # Title and Content
        slide = prs.slides.add_slide(slide_layout)
        
        shapes = slide.shapes
        title_shape = shapes.title
        body_shape = shapes.placeholders[1]
        
        title_shape.text = "Air Writing Recognition Result"
        
        tf = body_shape.text_frame
        tf.text = "Recognized Text:\n" + text
        
        if image_path and os.path.exists(image_path):
            # add image
            left = Inches(1)
            top = Inches(3)
            height = Inches(4)
            slide.shapes.add_picture(image_path, left, top, height=height)
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self.output_dir, f"presentation_{timestamp}.pptx")
        prs.save(filepath)
        print(f"PPT saved to {filepath}")
        return filepath
