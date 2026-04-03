import cv2
import numpy as np
import time
import math
import tkinter as tk
from tkinter import filedialog

from tracker import HandTracker
from canvas import DrawCanvas
from ui_manager import UIManager
from recognizer import TextRecognizer
from exporter import Exporter

def main():
    # Setup invisible root for tkinter dialogs
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)

    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)
    
    tracker = HandTracker(detectionCon=0.85)
    canvas = DrawCanvas(width=1280, height=720)
    ui = UIManager()
    
    # Lazy loaded recognizer
    recognizer = None
    exporter = Exporter()
    
    draw_color = (255, 0, 0)
    thickness = 5
    xp, yp = 0, 0
    
    last_action_time = 0
    recognized_text = ""
    is_dragging_image = False
    
    while True:
        success, img = cap.read()
        if not success:
            break
            
        img = cv2.flip(img, 1) # Flip horizontally for a mirror effect
        
        # 1. Find Hand Landmarks
        img = tracker.findHands(img)
        lmList = tracker.findPosition(img)
        
        if len(lmList) != 0:
            fingers = tracker.fingersUp(lmList)
            
            x1, y1 = lmList[8][1:] # Index finger tip
            xt, yt = lmList[4][1:] # Thumb tip
            
            # Distance between thumb and index for PINCH gesture
            pinch_dist = math.hypot(x1 - xt, y1 - yt)
            is_pinching = pinch_dist < 40
            
            # 2. Status Checks
            hover_action = ui.check_click((x1, y1))
            hover_image = canvas.is_over_image((x1, y1))
            
            # Pointer Visualizer
            cv2.circle(img, (x1, y1), 10, (200, 200, 200), 2)
            
            if is_pinching:
                # User is pinching! Draw mode disabled.
                xp, yp = 0, 0
                cv2.circle(img, (x1, y1), 10, (0, 255, 0), cv2.FILLED) # Green pointer when pinching
                
                if hover_action and time.time() - last_action_time > 0.5:
                    action = hover_action
                    if action == "color_red":
                        draw_color = (0, 0, 255)
                    elif action == "color_green":
                        draw_color = (0, 255, 0)
                    elif action == "color_blue":
                        draw_color = (255, 0, 0)
                    elif action == "color_black":
                        draw_color = (0, 0, 0) # Eraser
                    elif action == "pen_pencil":
                        thickness = 3
                    elif action == "pen_marker":
                        thickness = 15
                    elif action == "action_clear":
                        canvas.clear()
                    elif action == "action_undo":
                        canvas.undo()
                    elif action == "action_recognize":
                        if recognizer is None:
                            recognizer = TextRecognizer()
                        recognized_text = recognizer.recognize(canvas.get_canvas())
                        print("Text:", recognized_text)
                    elif action == "action_export_png":
                        exporter.export_image(canvas.get_canvas())
                    elif action == "action_export_ppt":
                        # Save temp image first
                        img_path = exporter.export_image(canvas.get_canvas())
                        exporter.export_ppt(recognized_text, img_path)
                    elif action == "action_import_img":
                        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
                        if file_path:
                            canvas.set_imported_image(file_path)
                    elif action == "action_del_img":
                        canvas.delete_imported_image()
                            
                    last_action_time = time.time()
                    
                # Handle dragging image
                elif hover_image or is_dragging_image:
                    is_dragging_image = True
                    canvas.set_image_pos((x1, y1))
                    
            else:
                # Not pinching. Stop dragging.
                is_dragging_image = False
                
                # 3. Drawing Mode - Index finger is up, middle is down, not over UI
                if fingers[1] and not fingers[2] and not hover_action and not hover_image:
                    cv2.circle(img, (x1, y1), 15, draw_color, cv2.FILLED)
                    
                    if xp == 0 and yp == 0:
                        xp, yp = x1, y1
                        canvas.save_state() # Save state when starting a new stroke
                    else:
                        # EMA Smoothing to reduce jaggedness (0.8 = more responsive, less lag)
                        alpha = 0.8
                        x1 = int(xp + alpha * (x1 - xp))
                        y1 = int(yp + alpha * (y1 - yp))
                        
                    canvas.draw_line((xp, yp), (x1, y1), draw_color, thickness)
                    xp, yp = x1, y1
                else:
                    # Reset xp, yp if conditions for drawing drop
                    xp, yp = 0, 0
                    
        else:
            xp, yp = 0, 0
            is_dragging_image = False
            
        # Merge canvas with original image
        img_gray = cv2.cvtColor(canvas.get_canvas(), cv2.COLOR_BGR2GRAY)
        _, img_inv = cv2.threshold(img_gray, 10, 255, cv2.THRESH_BINARY_INV)
        img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
        
        # apply inverse mask to original image, then add canvas
        img = cv2.bitwise_and(img, img_inv)
        img = cv2.bitwise_or(img, canvas.get_canvas())
        
        # Display Recognized Text if available
        if recognized_text:
            cv2.putText(img, f"Recognized: {recognized_text}", (20, 680), cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0), 2)
            
        # Draw UI
        img = ui.draw(img)
        
        cv2.imshow("Air Writing Recognition System", img)
        
        if cv2.waitKey(1) & 0xFF == 27: # ESC key
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
