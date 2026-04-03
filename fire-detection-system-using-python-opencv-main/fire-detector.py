import cv2
import numpy as np
import smtplib
import threading
import pygame

Alarm_Status = False
Email_Status = False
Fire_Reported = 0

# Initialize pygame mixer once
pygame.mixer.init()

def play_alarm_sound_function():
    pygame.mixer.music.load('alarm-sound.mp3')
    pygame.mixer.music.play(-1)  # loop continuously


def send_mail_function():

    recipientEmail = "Enter_Recipient_Email"
    recipientEmail = recipientEmail.lower()

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.login("Enter_Your_Email", "Enter_Your_Email_Password")
        server.sendmail(
            "Enter_Your_Email",
            recipientEmail,
            "Warning! Fire detected in the system"
        )
        print(f"Email sent to {recipientEmail}")
        server.close()

    except Exception as e:
        print(e)


# Use 0 for webcam OR give video path
video = cv2.VideoCapture(0)

while True:
    (grabbed, frame) = video.read()
    if not grabbed:
        break

    frame = cv2.resize(frame, (960, 540))

    blur = cv2.GaussianBlur(frame, (21, 21), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)

    lower = np.array([18, 50, 50], dtype="uint8")
    upper = np.array([35, 255, 255], dtype="uint8")

    mask = cv2.inRange(hsv, lower, upper)
    output = cv2.bitwise_and(frame, frame, mask=mask)

    no_red = cv2.countNonZero(mask)

    if int(no_red) > 15000:
        Fire_Reported += 1

    cv2.imshow("Fire Detection", output)

    if Fire_Reported >= 1:

        if not Alarm_Status:
            threading.Thread(target=play_alarm_sound_function).start()
            Alarm_Status = True

        if not Email_Status:
            threading.Thread(target=send_mail_function).start()
            Email_Status = True

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
video.release()