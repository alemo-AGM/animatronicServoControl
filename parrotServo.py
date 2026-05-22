import cv2
import mediapipe as mp
import serial
import math

#return new value for mouth servo
def mouth_change(mid,thumb):
    distance= math.dist(mid,thumb) #get distance between middle and thumb points
    return distance

#send new values to servo
def send_values(x,y,mouth):
    coordinates = f"{x},{y},{mouth}\r"
    board.write(coordinates.encode())
    print(x, y, mouth)

board = serial.Serial('COM12', 9600, write_timeout=0.1) #connect to uno port
#variables to store later values
thumbCoor = 0, 0
midCoor = 0, 0
xVal = 0
yVal = 0
mouthDistance = 0

cap = cv2.VideoCapture(0) #get frames from laptop camera
mphands = mp.solutions.hands #hand track variables
hands = mphands.Hands()
mpDraw= mp.solutions.drawing_utils

#get width and height of camera window
width = int(cap.get(3))
height = int(cap.get(4))
print(width) #640
print( height) #480

while True:
    ret, frame = cap.read()
    capRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(capRGB)

    if results.multi_hand_landmarks: #if hands detected
        for point in results.multi_hand_landmarks: #for each point on the hand
            # i = identification # of each point ; p = point
            for i, p in enumerate(point.landmark):
                h, w, c = frame.shape
                cx, cy = int(p.x * w), int(p.y * h) #coors of current point on frame
                #draw and mark hand points on frame
                cv2.circle(frame, (cx, cy), 10, (125, 0, 0), cv2.FILLED)
                cv2.putText(frame, str(int(i)), (cx-10, cy), cv2.FONT_ITALIC, 1, (0,0,0), 1)

                if (i==12): #if middle finger index
                    midCoor = cx, cy
                elif (i==4): #if thumb index
                    thumbCoor = cx,cy
                elif (i==9): #if center most index
                    xVal = cx
                    yVal = cy

            mpDraw.draw_landmarks(frame, point, mphands.HAND_CONNECTIONS) #draw points on frame

    mouthDistance = mouth_change(midCoor, thumbCoor)
    send_values(xVal, yVal, mouthDistance) #send frame values to ard

    cv2.imshow('Camera',frame) #display frame
    if cv2.waitKey(1) == ord('e'):
        break
cv2.waitKey(0)
cv2.destroyAllWindows()