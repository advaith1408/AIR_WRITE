import numpy as np
import cv2

class DrawCanvas:
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        # Black background canvas, 3 channels for RGB colors
        self.canvas = np.zeros((self.height, self.width, 3), np.uint8)
        self.history = []

    def save_state(self):
        """Save a copy of the canvas for undo."""
        # Simple history limit to avoid eating up memory
        if len(self.history) > 20: 
            self.history.pop(0)
        self.history.append(self.canvas.copy())

    def undo(self):
        """Restore the canvas state."""
        if len(self.history) > 0:
            self.canvas = self.history.pop()

    def clear(self):
        self.save_state()
        self.canvas = np.zeros((self.height, self.width, 3), np.uint8)

    def draw_line(self, pt1, pt2, color, thickness=5):
        if pt1[0] == 0 and pt1[1] == 0:
            return
        if color == (0, 0, 0):
            thickness = thickness * 4
        cv2.line(self.canvas, pt1, pt2, color, thickness)
        
    def set_imported_image(self, img_path):
        img = cv2.imread(img_path)
        if img is not None:
            # Resize
            self.imported_img = cv2.resize(img, (200, 200)) # Fixed size
            self.imported_img_pos = (self.width // 2 - 100, self.height // 2 - 100)

    def is_over_image(self, pt):
        if not hasattr(self, 'imported_img') or self.imported_img is None:
            return False
        x, y = self.imported_img_pos
        px, py = pt
        return x <= px <= x + 200 and y <= py <= y + 200

    def set_image_pos(self, pt):
        self.imported_img_pos = (pt[0] - 100, pt[1] - 100)

    def delete_imported_image(self):
        self.imported_img = None

    def get_canvas(self):
        if not hasattr(self, 'imported_img') or self.imported_img is None:
            return self.canvas
            
        out = self.canvas.copy()
        x, y = self.imported_img_pos
        x1 = max(0, x)
        y1 = max(0, y)
        x2 = min(self.width, x + 200)
        y2 = min(self.height, y + 200)
        
        ix1 = x1 - x
        iy1 = y1 - y
        ix2 = 200 - (x + 200 - x2)
        iy2 = 200 - (y + 200 - y2)
        
        if x1 < x2 and y1 < y2:
            out[y1:y2, x1:x2] = self.imported_img[iy1:iy2, ix1:ix2]
            
        return out
