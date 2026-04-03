import cv2

class Button:
    def __init__(self, x, y, w, h, text, color=(200, 200, 200), action_name=""):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.text = text
        self.color = color
        self.action_name = action_name

    def draw(self, img):
        # Draw translucent rectangle
        overlay = img.copy()
        cv2.rectangle(overlay, (self.x, self.y), (self.x + self.w, self.y + self.h), self.color, cv2.FILLED)
        alpha = 0.5
        img = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)
        
        cv2.rectangle(img, (self.x, self.y), (self.x + self.w, self.y + self.h), (50, 50, 50), 2)
        
        # Center text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        font_thickness = 1
        text_size = cv2.getTextSize(self.text, font, font_scale, font_thickness)[0]
        text_x = self.x + (self.w - text_size[0]) // 2
        text_y = self.y + (self.h + text_size[1]) // 2
        
        cv2.putText(img, self.text, (text_x, text_y), font, font_scale, (0, 0, 0), font_thickness)
        
        return img

    def is_over(self, point):
        px, py = point
        return self.x <= px <= self.x + self.w and self.y <= py <= self.y + self.h


class UIManager:
    def __init__(self):
        self.buttons = []
        self._init_buttons()
    
    def _init_buttons(self):
        # Tools (y=20, height=40)
        self.buttons.append(Button(20, 20, 80, 40, "Red", (0, 0, 255), "color_red"))
        self.buttons.append(Button(110, 20, 80, 40, "Green", (0, 255, 0), "color_green"))
        self.buttons.append(Button(200, 20, 80, 40, "Blue", (255, 0, 0), "color_blue"))
        self.buttons.append(Button(290, 20, 80, 40, "Eraser", (0, 0, 0), "color_black"))
        
        self.buttons.append(Button(380, 20, 80, 40, "Pencil", (200, 200, 200), "pen_pencil"))
        self.buttons.append(Button(470, 20, 80, 40, "Marker", (200, 200, 200), "pen_marker"))
        
        # Actions
        self.buttons.append(Button(560, 20, 80, 40, "Clear", (150, 150, 150), "action_clear"))
        self.buttons.append(Button(650, 20, 80, 40, "Undo", (150, 150, 150), "action_undo"))
        
        self.buttons.append(Button(740, 20, 140, 40, "Recognize Text", (100, 200, 100), "action_recognize"))
        
        self.buttons.append(Button(890, 20, 110, 40, "Export PNG", (250, 200, 150), "action_export_png"))
        self.buttons.append(Button(1010, 20, 110, 40, "Export PPT", (250, 150, 200), "action_export_ppt"))
        self.buttons.append(Button(1130, 20, 130, 40, "Import Img", (200, 250, 250), "action_import_img"))
        self.buttons.append(Button(1130, 70, 130, 40, "Del Img", (250, 150, 150), "action_del_img"))

    def draw(self, img):
        for btn in self.buttons:
            img = btn.draw(img)
        return img

    def check_click(self, point):
        """Returns action_name if a button is hovered, else None."""
        for btn in self.buttons:
            if btn.is_over(point):
                return btn.action_name
        return None
