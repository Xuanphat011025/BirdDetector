import os
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk

from detector import detect


def run_app():
    root = Tk()
    root.title("Nhận diện loài chim")
    root.geometry("1000x700")
    root.resizable(False, False)

    # =================== Tiêu đề ===================
    title = Label(
        root,
        text="HỆ THỐNG NHẬN DIỆN LOÀI CHIM",
        font=("Arial", 22, "bold")
    )
    title.pack(pady=15)

    # =================== Nút chọn ảnh ===================
    btn = Button(
        root,
        text="Chọn ảnh",
        font=("Arial", 14),
        command=lambda: choose_image()
    )
    btn.pack(pady=10)

    # =================== Khung ảnh ===================
    frame = Frame(root)
    frame.pack(pady=10)

    original_label = Label(
        frame,
        width=400,
        height=400,
        bd=2,
        relief="solid",
        text="Ảnh gốc"
    )
    original_label.grid(row=0, column=0, padx=20)

    result_label = Label(
        frame,
        width=400,
        height=400,
        bd=2,
        relief="solid",
        text="Ảnh kết quả"
    )
    result_label.grid(row=0, column=1, padx=20)

    # =================== Thông tin ===================
    bird_name = Label(
        root,
        text="Loài chim:",
        font=("Arial", 16)
    )
    bird_name.pack(pady=10)

    confidence = Label(
        root,
        text="Độ chính xác:",
        font=("Arial", 16)
    )
    confidence.pack()

    # =================== Hàm chọn ảnh ===================
    def choose_image():

        file_path = filedialog.askopenfilename(
            title="Chọn ảnh",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp")
            ]
        )

        if not file_path:
            return

        # Hiển thị ảnh gốc
        img = Image.open(file_path)
        img.thumbnail((350, 350))

        img_tk = ImageTk.PhotoImage(img)

        original_label.configure(image=img_tk, text="")
        original_label.image = img_tk

        # Chạy YOLO
        results = detect(file_path)

        # Hiển thị tên loài và độ chính xác
        if len(results[0].boxes) > 0:
            cls = int(results[0].boxes.cls[0])
            score = float(results[0].boxes.conf[0])
            name = results[0].names[cls]

            bird_name.config(text=f"Loài chim: {name}")
            confidence.config(text=f"Độ chính xác: {score*100:.2f}%")
        else:
            bird_name.config(text="Loài chim: Không phát hiện")
            confidence.config(text="Độ chính xác: 0%")

        # Lấy thư mục predict mới nhất
        predict_folder = "runs/detect"

        folders = [
            f for f in os.listdir(predict_folder)
            if os.path.isdir(os.path.join(predict_folder, f))
        ]

        newest = max(
            folders,
            key=lambda x: os.path.getmtime(os.path.join(predict_folder, x))
        )

        image_name = os.path.basename(file_path)

        result_path = os.path.join(
            predict_folder,
            newest,
            image_name
        )

        # Hiển thị ảnh kết quả
        img2 = Image.open(result_path)
        img2.thumbnail((350, 350))

        img2_tk = ImageTk.PhotoImage(img2)

        result_label.configure(image=img2_tk, text="")
        result_label.image = img2_tk

    root.mainloop()