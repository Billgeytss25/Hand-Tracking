import cv2
import numpy as np
import time

# -- COLOR PALETTE (BGR Format) --
CYAN = (255, 255, 0)      # Tony Stark Arc Reactor Blue
NEON_BLUE = (255, 200, 0) # Deeper Blue
ORANGE = (0, 165, 255)    # HUD Warning/Info
WHITE = (255, 255, 255)
DARK_BG = (10, 10, 10)    # Semi-transparent overlay


class VirtualButton:
    def __init__(self, x, y, w, h, text, action_type):
        self.pos = (x, y)
        self.size = (w, h)
        self.text = text
        self.action_type = action_type # 'lights', 'medical', 'quit'
        self.is_hovered = False
        self.last_click_time = 0

class AR_UI:
    def __init__(self):
        self.pTime = 0
        self.rotation_angle = 0 
        
        # -- STATE MACHINE FOR DEMO --
        self.lights_on = True # Smart Home State
        self.medical_mode = False # Medical/Rontgen State (Skeleton View)
        
        # -- DEFINE BUTTONS --
        # Layout: Top Right area
        self.buttons = [
            VirtualButton(1000, 100, 250, 60, "LIGHTS: ON", 'lights'),
            VirtualButton(1000, 180, 250, 60, "MODE: STARK", 'medical'),
            VirtualButton(1000, 260, 250, 60, "SYS: EXIT", 'quit')
        ]

    def update(self):
        """Updates animation states (like rotation). Call this once per frame."""
        self.rotation_angle += 2
        if self.rotation_angle > 360: self.rotation_angle = 0

    def draw_interactive_panel(self, img, cursor_point=None, is_clicking=False):
        """Draws the transparent interface and handles interactions."""
        overlay = img.copy()
        
        # 1. Draw Buttons
        for btn in self.buttons:
            x, y = btn.pos
            w, h = btn.size
            
            # Check Collision
            btn.is_hovered = False
            if cursor_point:
                cx, cy = cursor_point
                if x < cx < x + w and y < cy < y + h:
                    btn.is_hovered = True
                    
                    # Check Click (Debounce: Ensure 0.5s between clicks)
                    if is_clicking and (time.time() - btn.last_click_time > 0.5):
                        self.handle_click(btn)
                        btn.last_click_time = time.time()

            # Dynamic Colors based on State
            if btn.is_hovered:
                color = (0, 255, 0) if is_clicking else (255, 255, 255) # Green if clicking, White if hover
                thickness = -1 # Fill
            else:
                color = ORANGE
                thickness = 2 # Border only

            # Specific State Visuals (Toggle Text updates)
            if btn.action_type == 'lights':
                btn.text = "LIGHTS: ON" if self.lights_on else "LIGHTS: OFF"
            elif btn.action_type == 'medical':
                btn.text = "MODE: MEDICAL" if self.medical_mode else "MODE: STARK"

            # Draw Button Box
            cv2.rectangle(img, (x, y), (x + w, y + h), color, thickness)
            # Text
            cv2.putText(img, btn.text, (x + 20, y + 40), 
                        cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255) if ((thickness == -1) or btn.is_hovered) else color, 2)

        return img

    def handle_click(self, btn):
        """Logic for what happens when a button is clicked."""
        if btn.action_type == 'lights':
            self.lights_on = not self.lights_on
        elif btn.action_type == 'medical':
            self.medical_mode = not self.medical_mode
        elif btn.action_type == 'quit':
            # Create a flag file or just return a signal?? 
            # For simplicity, we just print here, but Main loop needs to know.
            # We can use a shared state variable or just force exit (brutal but effective)
            print("EXIT SIGNAL RECEIVED")
            raise KeyboardInterrupt("Quit Button Pressed")

    def draw_hud_static(self, img):
        """Draws the static overlay frames and text."""
        h, w, c = img.shape
        
        # -- SMART HOME SIMULATION (Dimmer) --
        if not self.lights_on:
            # Darken the screen to simulate "Lights Off"
            overlay = img.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
            cv2.putText(img, "NIGHT MODE ACTIVE", (w//2 - 100, h - 100), cv2.FONT_HERSHEY_SIMPLEX, 1, WHITE, 2)

        # 1. Corner Brackets (Corners of the screen)
        thick = 2
        ln = 40
        
        # Top Left
        cv2.line(img, (20, 20), (20+ln, 20), CYAN, thick)
        cv2.line(img, (20, 20), (20, 20+ln), CYAN, thick)
        # Top Right
        cv2.line(img, (w-20, 20), (w-20-ln, 20), CYAN, thick)
        cv2.line(img, (w-20, 20), (w-20, 20+ln), CYAN, thick)
        # Bottom Left
        cv2.line(img, (20, h-20), (20+ln, h-20), CYAN, thick)
        cv2.line(img, (20, h-20), (20, h-20-ln), CYAN, thick)
        # Bottom Right
        cv2.line(img, (w-20, h-20), (w-20-ln, h-20), CYAN, thick)
        cv2.line(img, (w-20, h-20), (w-20, h-20-ln), CYAN, thick)

        # 2. Tech Text / System Info
        cv2.putText(img, "STARK INDUSTRIES // SYSTEM ONLINE", (40, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, CYAN, 1)
        
        cv2.putText(img, "PROTOCOL: HAND_TRACKING_V2", (40, h-40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, ORANGE, 1)

        # 3. FPS Counter
        cTime = time.time()
        fps = 1 / (cTime - self.pTime) if (cTime - self.pTime) > 0 else 0
        self.pTime = cTime
        cv2.putText(img, f'FPS: {int(fps)}', (w-120, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return img

    def draw_hand_augmentation(self, img, lmList, bbox):
        """Draws the dynamic AR elements on the hand."""
        if not lmList:
            return img

        # Determine Visual Style based on Mode
        line_color = WHITE if self.medical_mode else CYAN
        node_color = (100, 100, 255) if self.medical_mode else ORANGE # Red-ish for Medical?
        
        x_min, y_min, x_max, y_max = bbox
        cx_hand, cy_hand = lmList[9][1], lmList[9][2] # Index Finger knuckle approximately center palm

        # 1. Draw "Skeleton" Connections
        connections = [
            (0,1), (1,2), (2,3), (3,4),         # Thumb
            (0,5), (5,6), (6,7), (7,8),         # Index
            (0,9), (9,10), (10,11), (11,12),    # Middle
            (0,13), (13,14), (14,15), (15,16),  # Ring
            (0,17), (17,18), (18,19), (19,20),  # Pinky
            (5,9), (9,13), (13,17), (0,17)      # Palm base
        ]

        # Draw Lines
        for p1, p2 in connections:
            x1, y1 = lmList[p1][1], lmList[p1][2]
            x2, y2 = lmList[p2][1], lmList[p2][2]
            cv2.line(img, (x1, y1), (x2, y2), line_color, 1)

        # 2. Draw "Joint Nodes"
        for id, cx, cy in lmList:
            if id in [4, 8, 12, 16, 20]: # Tips
                cv2.circle(img, (cx, cy), 8, node_color, -1)
                # Cursor Visual: If Index Finger (8), draw extra circle
                if id == 8: 
                    cv2.circle(img, (cx, cy), 15, WHITE, 2) # Cursor Ring
            else:
                cv2.circle(img, (cx, cy), 4, line_color, -1)

        # 3. Dynamic Rotating Arc Reactor (ONLY IN STARK MODE)
        if not self.medical_mode:
            # Use self.rotation_angle which is updated in update()
            radius = int(abs(x_max - x_min) * 0.6)
            if radius < 20: radius = 20
            
            # Draw Concentric Circles
            cv2.circle(img, (cx_hand, cy_hand), radius, NEON_BLUE, 1)
            cv2.circle(img, (cx_hand, cy_hand), int(radius*0.8), CYAN, 1)
            
            # Rotating Tick Marks
            cv2.ellipse(img, (cx_hand, cy_hand), (radius+10, radius+10), self.rotation_angle, 0, 60, ORANGE, 2)
            cv2.ellipse(img, (cx_hand, cy_hand), (radius+10, radius+10), self.rotation_angle + 120, 0, 60, ORANGE, 2)
            cv2.ellipse(img, (cx_hand, cy_hand), (radius+10, radius+10), self.rotation_angle + 240, 0, 60, ORANGE, 2)
        else:
            # RONTGEN MODE: Display Bone Data overlays
            cv2.putText(img, "DENSITY: 98%", (x_max, y_min), cv2.FONT_HERSHEY_PLAIN, 1, WHITE, 1)
            cv2.putText(img, "FRACTURE: NONE", (x_max, y_min+20), cv2.FONT_HERSHEY_PLAIN, 1, WHITE, 1)

        return img

        # 4. Floating Data near the Hand
        cv2.putText(img, f"X:{cx_hand} Y:{cy_hand}", (x_max + 10, y_min + 10), 
                    cv2.FONT_HERSHEY_PLAIN, 1, WHITE, 1)
        cv2.putText(img, "TARGET LOCKED", (x_max + 10, y_min + 30), 
                    cv2.FONT_HERSHEY_PLAIN, 1, ORANGE, 1)

        return img

    def draw_scan_lines(self, img):
        # Optional: Add faint scan lines for that CRT/Monitor look
        h, w, c = img.shape
        step = 5
        color = (0, 20, 0) # Very faint green
        # Drawing every line is expensive in python loop, simpler to use blend? 
        # Skipping for performance on "laptop kentang" optimization, 
        # but the request said RTX 2050 so we could... 
        # let's stick to clean vectors first.
        return img
