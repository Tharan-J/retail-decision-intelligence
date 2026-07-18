import cv2

from perception.detector import PersonDetector


detector = PersonDetector()


cap = cv2.VideoCapture("dataset/Train/Returning/Copy of Copy of Alif Store-Picking and Returning-2")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    detections = detector.detect(frame)

    for det in detections:

        x1, y1, x2, y2 = det["bbox"]

        cv2.rectangle(

            frame,

            (x1, y1),

            (x2, y2),

            (0,255,0),

            2

        )

        cv2.putText(

            frame,

            f'{det["confidence"]:.2f}',

            (x1, y1-10),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.6,

            (0,255,0),

            2

        )

    cv2.imshow("Detector", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()

cv2.destroyAllWindows()