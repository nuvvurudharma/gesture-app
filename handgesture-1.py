import cv2
import mediapipe as mp
import math

# ---------------- MEDIAPIPE ----------------
mp_hands=mp.solutions.hands
mp_draw=mp.solutions.drawing_utils

hands=mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

tip_ids=[4,8,12,16,20]


# -------- Distance Helper --------
def dist(p1,p2):
    return math.hypot(
        p1[0]-p2[0],
        p1[1]-p2[1]
    )


# -------- Finger State --------
def fingers_up(lm):

    fingers=[]

    # thumb
    if lm[4][0] > lm[3][0]:
        fingers.append(1)
    else:
        fingers.append(0)

    # four fingers
    for i in range(1,5):
        if lm[tip_ids[i]][1] < lm[tip_ids[i]-2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


# -------- Gesture Prediction --------
def detect_gesture(lm):

    f=fingers_up(lm)

    thumb,index,middle,ring,pinky=f

    pinch=dist(lm[4],lm[8])<40

    # 1
    if f==[0,0,0,0,0]:
        return "FIST"

    #2
    elif f==[1,1,1,1,1]:
        return "OPEN PALM"

    #3
    elif f==[0,1,0,0,0]:
        return "ONE"

    #4
    elif f==[0,1,1,0,0]:
        return "TWO"

    #5
    elif f==[0,1,1,1,0]:
        return "THREE"

    #6
    elif f==[0,1,1,1,1]:
        return "FOUR"

    #7
    elif f==[1,1,1,1,1]:
        return "FIVE"

    #8
    elif f==[0,1,1,0,0]:
        return "PEACE"

    #9
    elif f==[1,0,0,0,0] and lm[4][1] < lm[3][1]:
        return "THUMBS UP"

    #10
    elif f==[1,0,0,0,0] and lm[4][1] > lm[3][1]:
        return "THUMBS DOWN"

    #11
    elif f==[1,1,0,0,1]:
        return "ROCK"

    #12
    elif f==[1,0,0,0,1]:
        return "CALL ME"

    #13
    elif pinch and middle and ring and pinky:
        return "OK"

    #14
    elif f==[0,1,0,0,0] and lm[8][0] < lm[6][0]:
        return "POINT LEFT"

    #15
    elif f==[0,1,0,0,0] and lm[8][0] > lm[6][0]:
        return "POINT RIGHT"

    #16
    elif f==[1,1,0,0,0]:
        return "GUN"

    #17
    elif f==[1,1,0,0,1]:
        return "SPIDERMAN"

    #18
    elif f==[1,1,0,0,1]:
        return "LOVE SIGN"

    #19
    elif index and not middle and not ring and not pinky:
        return "INDEX UP"

    #20
    elif index and lm[8][1] > lm[6][1]:
        return "INDEX DOWN"

    #21
    elif index and middle and dist(lm[8],lm[12])>60:
        return "VICTORY"

    #22
    elif f==[0,0,1,0,0]:
        return "MIDDLE FINGER"

    #23
    elif f==[0,0,0,1,0]:
        return "RING FINGER"

    #24
    elif f==[0,0,0,0,1]:
        return "PINKY"

    #25
    elif thumb and index and not middle:
        return "THUMB INDEX"

    #26
    elif thumb and pinky and not index:
        return "THUMB PINKY"

    #27
    elif index and middle and ring and not pinky:
        return "SALUTE"

    #28
    elif pinch:
        return "PINCH"

    #29
    elif dist(lm[8],lm[0])<60:
        return "GRAB"

    #30
    elif all(v==1 for v in f):
        return "STOP"

    else:
        return "UNKNOWN"



# -------- WEBCAM --------
cap=cv2.VideoCapture(0)

while True:

    success,frame=cap.read()

    if not success:
        break

    frame=cv2.flip(frame,1)

    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

    results=hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand in results.multi_hand_landmarks:

            lm=[]

            h,w,c=frame.shape

            for id,point in enumerate(hand.landmark):
                x=int(point.x*w)
                y=int(point.y*h)
                lm.append((x,y))

            if len(lm):
                gesture=detect_gesture(lm)

                cv2.putText(
                    frame,
                    gesture,
                    (40,80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.5,
                    (0,255,0),
                    4
                )

            mp_draw.draw_landmarks(
                frame,
                hand,
                mp_hands.HAND_CONNECTIONS
            )

    cv2.imshow("30 Gesture Prediction",frame)

    if cv2.waitKey(1)==ord("q"):
        break


cap.release()
cv2.destroyAllWindows()




#/opt/homebrew/bin/python3.11 handgesture-1.py
#to run the code 