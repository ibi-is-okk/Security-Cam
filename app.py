import cv2
import face_recognition
import ctypes
import os
import time
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

# Configuration
BASE_DIR = "my_faces"
LOCK_THRESHOLD = 5

class SecurityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CamLock Security")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        # Keep track of active threads/variables
        self.monitoring = False
        self.monitor_thread = None
        self.video_capture = None
        
        # Ensure directory exists
        if not os.path.exists(BASE_DIR):
            os.makedirs(BASE_DIR)
            
        self.build_ui()

    def build_ui(self):
        # Title Label
        title_lbl = tk.Label(self.root, text="CamLock Security System", font=("Helvetica", 16, "bold"))
        title_lbl.pack(pady=20)
        
        # Status Label
        self.status_lbl = tk.Label(self.root, text="Status: Inactive", font=("Helvetica", 11), fg="gray")
        self.status_lbl.pack(pady=10)
        
        # Buttons Frame
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        
        self.start_btn = tk.Button(btn_frame, text="Start Shield", width=15, bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"), command=self.start_monitoring)
        self.start_btn.grid(row=0, column=0, padx=5, pady=5)
        
        self.stop_btn = tk.Button(btn_frame, text="Stop Shield", width=15, bg="#f44336", fg="white", font=("Helvetica", 10, "bold"), command=self.stop_monitoring, state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=1, padx=5, pady=5)
        
        reg_btn = tk.Button(self.root, text="Register New Face", width=32, bg="#2196F3", fg="white", font=("Helvetica", 10), command=self.register_new_user)
        reg_btn.pack(pady=5)

    def load_all_users(self):
        known_encodings = []
        known_names = []
        valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')

        if not os.path.exists(BASE_DIR) or not os.listdir(BASE_DIR):
            return [], []

        for item in os.listdir(BASE_DIR):
            item_path = os.path.join(BASE_DIR, item)
            if os.path.isdir(item_path):
                user_name = item.upper()
                for filename in os.listdir(item_path):
                    if filename.lower().endswith(valid_extensions):
                        file_path = os.path.join(item_path, filename)
                        try:
                            image = face_recognition.load_image_file(file_path)
                            encodings = face_recognition.face_encodings(image)
                            if len(encodings) > 0:
                                known_encodings.append(encodings[0])
                                known_names.append(user_name)
                        except Exception:
                            pass
        return known_encodings, known_names

    def start_monitoring(self):
        known_encodings, known_names = self.load_all_users()
        if not known_encodings:
            messagebox.showerror("Error", "No registered profiles found in 'my_faces'. Please register a face first.")
            return
            
        self.monitoring = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_lbl.config(text="🛡️ SHIELD ACTIVE (Monitoring...)", fg="green")
        
        # Start the loop in a background thread so the window doesn't freeze
        self.monitor_thread = threading.Thread(target=self.monitor_loop, args=(known_encodings, known_names), daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self):
        self.monitoring = False
        self.status_lbl.config(text="Status: Inactive", fg="gray")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def monitor_loop(self, known_encodings, known_names):
        self.video_capture = cv2.VideoCapture(0)
        unauthorized_frame_count = 0

        while self.monitoring:
            ret, frame = self.video_capture.read()
            if not ret:
                break

            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

            intruder_detected = False
            if len(face_encodings) > 0:
                for face_encoding in face_encodings:
                    matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
                    if not True in matches:
                        intruder_detected = True
                        break
            
            if intruder_detected:
                unauthorized_frame_count += 1
                if unauthorized_frame_count >= LOCK_THRESHOLD:
                    self.video_capture.release()
                    self.root.after(0, self.stop_monitoring) # Safely update UI from thread
                    ctypes.windll.user32.LockWorkStation()
                    break
            else:
                unauthorized_frame_count = 0
                
            # Yield brief control to keep processing smooth
            time.sleep(0.1)

        if self.video_capture:
            self.video_capture.release()

    def register_new_user(self):
        username = simpledialog.askstring("Register Face", "Enter name for new user:").strip().lower()
        if not username:
            return
            
        user_folder = os.path.join(BASE_DIR, username)
        os.makedirs(user_folder, exist_ok=True)
        
        messagebox.showinfo("Registration", "Webcam will open. Please look at the lens. 5 photos will automatically capture.")
        
        cap = cv2.VideoCapture(0)
        photos_taken = 0
        
        while photos_taken < 5:
            ret, frame = cap.read()
            if not ret:
                continue
                
            # Save photos silently behind scenes
            photo_path = os.path.join(user_folder, f"face_{photos_taken+1}.jpg")
            cv2.imwrite(photo_path, frame)
            
            # Simulated visual flash update
            flash = frame.copy()
            flash[:] = 255
            cv2.imshow("Registering face...", flash)
            cv2.waitKey(100)
            time.sleep(1.5)
            photos_taken += 1
            
        cap.release()
        cv2.destroyAllWindows()
        messagebox.showinfo("Success", f"Face registered successfully for {username.upper()}!")

if __name__ == "__main__":
    root = tk.Tk()
    app = SecurityApp(root)
    root.mainloop()