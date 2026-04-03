import easyocr
import cv2
import numpy as np

class TextRecognizer:
    def __init__(self):
        print("Initializing EasyOCR Model...")
        # 'en' for English. Loading to CPU/GPU depends on easyocr internal availability.
        self.reader = easyocr.Reader(['en'], gpu=False) 
        pass

    def recognize(self, canvas_img):
        # The canvas is likely a black background with colored lines.
        # It's better for OCR to have black text on white background or similar high contrast.
        # We will convert it to grayscale
        gray = cv2.cvtColor(canvas_img, cv2.COLOR_BGR2GRAY)
        
        _, thresh = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
        
        # Dilate strokes to bridge gaps and make text bolder for OCR
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        dilated = cv2.dilate(thresh, kernel, iterations=2)
        
        # Blur the harsh jagged edges
        blurred = cv2.GaussianBlur(dilated, (5, 5), 0)
        
        inverted = cv2.bitwise_not(blurred)
        
        print("Running recognition...")
        results = self.reader.readtext(inverted, paragraph=True)
        
        text_lines = []
        for result in results:
            # result might be (bbox, text) or (bbox, text, prob) depending on paragraph config
            text_lines.append(result[1])
        
        return "\n".join(text_lines)
