import cv2
import time
from hand_tracking_module import HandDetector
from ui_drawer import AR_UI

def main():
    # 1. Setup Camera
    cap = cv2.VideoCapture(0) # 0 is usually the default webcam
    
    # Set Resolution (HD is good for that crisp detail)
    wCam, hCam = 1280, 720
    cap.set(3, wCam)
    cap.set(4, hCam)

    # 2. Load Modules
    detector = HandDetector(detectionCon=0.7, maxHands=2) # ACTIVATED: 2 Hands Tracking (Dual Wield)
    ui = AR_UI()

    print("STARK INDUSTRIES SYSTEM INITIALIZING...")
    print("NOTE: Click the Camera Window first, then press 'q' properly to exit.")

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to read from camera!")
            break

        # -- Mirror the image for natural interaction --
        img = cv2.flip(img, 1)

        # -- 1. Detect Hands --
        img = detector.findHands(img, draw=False) 
        
        # -- Update UI Animation State (Once per frame) --
        ui.update()

        
        # -- 2. Process All Detected Hands & Interaction --
        cursor_point = None
        is_clicking = False

        if detector.results.multi_hand_landmarks:
            # We iterate differently to prioritize the "Acting Hand" for cursor
            # For simplicity: The first detected hand acts as the cursor controller
            
            # --- CURSOR LOGIC (Hand 0) ---
            lmList0, _ = detector.findPosition(img, handNo=0, draw=False)
            if lmList0:
                # Index Finger Tip (8) is the Cursor
                x1, y1 = lmList0[8][1], lmList0[8][2]
                cursor_point = (x1, y1)

                # Thumb Tip (4)
                x2, y2 = lmList0[4][1], lmList0[4][2]

                # Check Distance for Click (Hypotenuse)
                import math
                length = math.hypot(x2 - x1, y2 - y1)
                
                # Feedback: Draw Line between Index and Thumb if close
                if length < 60:
                    cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # CLICK THRESHOLD
                if length < 30:
                    cv2.circle(img, ( (x1+x2)//2, (y1+y2)//2 ), 10, (0, 255, 0), -1)
                    is_clicking = True

            # --- RENDER ALL HANDS ---
            for hand_idx in range(len(detector.results.multi_hand_landmarks)):
                lmList, bbox = detector.findPosition(img, handNo=hand_idx, draw=False)
                if lmList:
                     img = ui.draw_hand_augmentation(img, lmList, bbox)

        # -- 3. Draw INTERACTIVE HUD (Virtual Buttons) --
        # Pass cursor and click state to UI
        try:
            img = ui.draw_interactive_panel(img, cursor_point, is_clicking)
        except KeyboardInterrupt:
            # Caught the "Quit" button signal
            break

        # -- 4. Draw Static HUD --
        img = ui.draw_hud_static(img)
        
        # -- 5. Display --
        cv2.imshow("Hand Tracking AR UI - Stark Tech", img)

        # Exit Strategy: Wait slightly longer (5ms) to catch the keypress better
        if cv2.waitKey(5) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
