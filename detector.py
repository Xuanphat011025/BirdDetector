from ultralytics import YOLO

model = YOLO("nhn-din-loi-chim.pt")


def detect(image_path):
    results = model.predict(
        source=image_path,
        save=True,
        conf=0.5
    )
    return results