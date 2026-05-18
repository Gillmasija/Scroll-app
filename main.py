import cv2
import mediapipe as mp
import pyautogui
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

prev_y = None
scroll_sensitivity = 30   # adjust for faster/slower scroll
delay = 0.05             # small delay for smoothness
last_scroll_time = 0

while True:
    _, img = cap.read()
    img = cv2.flip(img, 1)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(img, hand, mp_hands.HAND_CONNECTIONS)

        # Get index finger tip position (landmark 8)
        index_finger = hand.landmark[8]
        h, w, _ = img.shape
        y = int(index_finger.y * h)

        if prev_y is not None:
            dy = y - prev_y

            # Add delay control
            current_time = time.time()
            if current_time - last_scroll_time > delay:

                if abs(dy) > 5:  # ignore small movements
                    scroll_amount = int(-dy * scroll_sensitivity / 10)
                    pyautogui.scroll(scroll_amount)

                    if dy > 0:
                        text = "Scrolling Down"
                    else:
                        text = "Scrolling Up"

                    last_scroll_time = current_time
                else:
                    text = "Stable"
            else:
                text = "Waiting..."

        else:
            text = "Tracking..."

        prev_y = y

        cv2.putText(img, text, (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    cv2.imshow("Gesture Scroll Control", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()