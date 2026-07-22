import os
from ultralytics import YOLO


MODEL_PATH = "birdvns.pt"
model = YOLO(MODEL_PATH)

def detect(source_path):
    """
    Hàm nhận diện chung cho cả Ảnh (.jpg, .png) và Video (.mp4, .avi).
    YOLO sẽ tự động xử lý và lưu kết quả vào thư mục runs/detect/
    """
    results = model.predict(
        source=source_path,
        save=True,       
        conf=0.25,        
        exist_ok=True     
    )
    return results