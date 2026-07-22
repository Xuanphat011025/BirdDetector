import os
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
from ultralytics import YOLO

MODEL_PATH = "birdvns.pt"
model = YOLO(MODEL_PATH)

def run_app():
    root = Tk()
    root.title("Hệ Thống Nhận Diện Loài Chim - Chế Độ Video (Real-time)")
    root.geometry("950x730")
    root.resizable(False, False)

    # Các biến trạng thái điều khiển Video
    is_playing = False
    is_paused = False  # Cờ theo dõi trạng thái Tạm dừng
    cap = None

    # ================= Tiêu đề =================
    Label(
        root, 
        text="🎥 NHẬN DIỆN LOÀI CHIM QUA VIDEO (REAL-TIME)", 
        font=("Arial", 20, "bold"), 
        fg="#1A5276"
    ).pack(pady=10)

    # ================= Khung chứa nút bấm =================
    btn_frame = Frame(root)
    btn_frame.pack(pady=5)

    btn_choose = Button(
        btn_frame, 
        text="📂 Chọn Video", 
        font=("Arial", 12, "bold"), 
        bg="#2980B9", 
        fg="white", 
        padx=10, 
        command=lambda: start_video()
    )
    btn_choose.grid(row=0, column=0, padx=10)

    # Đã đổi nút Stop thành nút Pause/Resume
    btn_pause = Button(
        btn_frame, 
        text="⏸ Tạm Dừng", 
        font=("Arial", 12, "bold"), 
        bg="#F39C12", 
        fg="white", 
        padx=10, 
        command=lambda: toggle_pause()
    )
    btn_pause.grid(row=0, column=1, padx=10)

    # ================= Khung hiển thị Frame =================
    frame_video = Frame(root)
    frame_video.pack(pady=10)

    original_label = Label(frame_video, width=400, height=380, bd=2, relief="groove", text="Frame Gốc")
    original_label.grid(row=0, column=0, padx=15)

    result_label = Label(frame_video, width=400, height=380, bd=2, relief="groove", text="Frame Nhận Diện AI")
    result_label.grid(row=0, column=1, padx=15)

    # ================= Khung hiển thị Thông tin =================
    lbl_bird_name = Label(root, text="Loài chim: Chưa phát video", font=("Arial", 16, "bold"), fg="#117A65")
    lbl_bird_name.pack(pady=5)

    lbl_confidence = Label(root, text="Độ chính xác: 0%", font=("Arial", 15), fg="#B03A2E")
    lbl_confidence.pack()

    lbl_frame_status = Label(root, text="Trạng thái: Đang chờ file...", font=("Arial", 11, "italic"), fg="#7F8C8D")
    lbl_frame_status.pack(pady=5)

    # ================= CÁC HÀM XỬ LÝ =================
    
    def toggle_pause():
        nonlocal is_paused, is_playing
        if not is_playing:
            return  # Nếu video chưa chạy thì nút này không có tác dụng
            
        is_paused = not is_paused
        if is_paused:
            # Chuyển sang trạng thái Tạm Dừng (Nút màu Xanh lá)
            btn_pause.config(text="▶ Tiếp Tục", bg="#27AE60")
            lbl_frame_status.config(text="Trạng thái: ⏸ Video đang tạm dừng.")
        else:
            # Chuyển sang trạng thái Phát tiếp (Nút màu Cam)
            btn_pause.config(text="⏸ Tạm Dừng", bg="#F39C12")
            lbl_frame_status.config(text="Trạng thái: ▶ Đang phát video...")

    def start_video():
        nonlocal is_playing, is_paused, cap
        file_path = filedialog.askopenfilename(
            title="Chọn Video Chim",
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv")]
        )
        if not file_path:
            return

        # Nếu có video cũ đang chạy thì giải phóng
        if cap and cap.isOpened():
            cap.release()
            
        cap = cv2.VideoCapture(file_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        delay = int(1000 / fps) if fps > 0 else 30
        
        # Reset lại tất cả trạng thái khi bật video mới
        is_playing = True
        is_paused = False  
        btn_pause.config(text="⏸ Tạm Dừng", bg="#F39C12") 
        lbl_frame_status.config(text=f"Đang phân tích realtime: {os.path.basename(file_path)}")

        def play_frame():
            nonlocal is_playing, is_paused, cap
            if not is_playing or not cap.isOpened():
                return

            # NẾU ĐANG TẠM DỪNG -> Chờ 1 chút rồi gọi lại chính nó, không đọc ảnh mới
            if is_paused:
                root.after(delay, play_frame)
                return

            ret, frame = cap.read()
            if not ret:
                is_playing = False
                lbl_frame_status.config(text="Trạng thái: ✅ Đã phát xong toàn bộ video!")
                btn_pause.config(text="⏹️ Kết Thúc", bg="#7F8C8D") # Xám mờ khi hết video
                return

            # 1. Chuẩn bị frame gốc (RGB)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_orig = Image.fromarray(frame_rgb)
            img_orig.thumbnail((380, 380))
            tk_orig = ImageTk.PhotoImage(img_orig)
            original_label.configure(image=tk_orig, text="")
            original_label.image = tk_orig

            # 2. AI Dự đoán
            results = model.predict(source=frame, conf=0.25, verbose=False)
            res = results[0]

            # 3. Cập nhật Text
            if len(res.boxes) > 0:
                top_box = res.boxes[0]
                cls_id = int(top_box.cls[0])
                conf_score = float(top_box.conf[0]) * 100
                bird_type = res.names[cls_id]

                lbl_bird_name.config(text=f"Loài chim phát hiện: {bird_type.upper()}")
                lbl_confidence.config(text=f"Độ chính xác: {conf_score:.2f}%")
            else:
                lbl_bird_name.config(text="Loài chim phát hiện: Không tìm thấy")
                lbl_confidence.config(text="Độ chính xác: --%")

            # 4. Hiển thị Frame nhận diện
            annotated_bgr = res.plot()
            annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)
            img_res = Image.fromarray(annotated_rgb)
            img_res.thumbnail((380, 380))
            tk_res = ImageTk.PhotoImage(img_res)
            result_label.configure(image=tk_res, text="")
            result_label.image = tk_res

            # Tự động gọi lại frame kế tiếp
            root.after(delay, play_frame)

        # Bắt đầu vòng lặp phát video
        play_frame()

    root.mainloop()