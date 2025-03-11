import tkinter as tk
from tkinter import ttk
import cv2
import numpy as np
import pyttsx3
import threading
from PIL import Image, ImageTk
from ultralytics import YOLO
from datetime import datetime, timedelta


class CraterNavigationApp:
    def __init__(self, root, model_path='crater_detector.pt'):
        self.root = root
        self.root.title("Crater Navigation System")

        # Initialize core components
        self.model_path = model_path
        self.navigator = None
        self.is_running = False
        self.processing_thread = None

        # Create GUI components
        self.create_widgets()
        self.setup_layout()

        # Configure GUI update
        self.update_interval = 30  # ms
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        # Video display
        self.video_label = ttk.Label(self.root)

        # Control panel
        self.start_btn = ttk.Button(self.root, text="Start Detection", command=self.start_processing)
        self.terminate_btn = ttk.Button(self.root, text="Terminate", command=self.stop_processing, state=tk.DISABLED)
        self.conf_label = ttk.Label(self.root, text="Confidence Threshold:")
        self.conf_scale = ttk.Scale(self.root, from_=0.1, to=1.0, value=0.7)
        self.status_label = ttk.Label(self.root, text="Status: Idle")
        self.command_label = ttk.Label(self.root, text="Current Command: None",
                                       font=('Helvetica', 14, 'bold'))

    def setup_layout(self):
        # Video display
        self.video_label.grid(row=0, column=0, columnspan=3, padx=10, pady=10)

        # Control panel
        self.start_btn.grid(row=1, column=0, padx=5, pady=5)
        self.terminate_btn.grid(row=1, column=1, padx=5, pady=5)
        self.conf_label.grid(row=2, column=0, padx=5, pady=5)
        self.conf_scale.grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky='ew')
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)
        self.command_label.grid(row=4, column=0, columnspan=3, pady=5)

    def start_processing(self):
        if not self.is_running:
            self.is_running = True
            self.navigator = CraterNavigator(self.model_path, self.conf_scale.get())
            self.start_btn.config(state=tk.DISABLED)
            self.terminate_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Status: Initializing...")

            self.processing_thread = threading.Thread(target=self.process_video, daemon=True)
            self.processing_thread.start()
            self.status_label.config(text="Status: Processing")

    def stop_processing(self):
        if self.is_running:
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.terminate_btn.config(state=tk.DISABLED)
            self.status_label.config(text="Status: Terminating...")

            if self.navigator:
                self.navigator.cleanup()
                self.navigator = None
            self.status_label.config(text="Status: Idle")
            self.command_label.config(text="Current Command: None", foreground='black')
            self.video_label.config(image='')

    def process_video(self):
        while self.is_running and self.navigator.cap.isOpened():
            ret, frame = self.navigator.cap.read()
            if ret:
                processed_frame = self.navigator.process_frame(frame)
                self.root.after(self.update_interval, self.update_gui, processed_frame)

    def update_gui(self, frame):
        if not self.is_running:
            return

        # Convert OpenCV frame to Tkinter image
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img)
        imgtk = ImageTk.PhotoImage(image=img)

        # Update video label
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

        # Update command display
        current_command = self.navigator.current_command
        self.command_label.config(text=f"Current Command: {current_command}")
        color = "red" if current_command else "black"
        self.command_label.config(foreground=color)

        # Update confidence threshold
        self.navigator.conf_threshold = self.conf_scale.get()

    def on_close(self):
        self.stop_processing()
        self.root.destroy()


class CraterNavigator:
    def __init__(self, model_path, conf_threshold):
        # Initialize model
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold
        self.current_command = None

        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open video device")

        # Text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.last_command_time = datetime.now()
        self.command_cooldown = timedelta(seconds=2)

        # Frame dimensions
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fov_reduction = 50

    def process_frame(self, frame):
        # Process detection frame
        detection_frame = frame[:, self.fov_reduction:-self.fov_reduction]
        results = self.model.predict(
            source=detection_frame,
            conf=self.conf_threshold,
            verbose=False
        )

        # Analyze detections and generate commands
        self.current_command = self.analyze_detections(results)
        if self.current_command:
            self.speak_command()

        # Annotate frame
        annotated_frame = results[0].plot()
        frame[:, self.fov_reduction:-self.fov_reduction] = annotated_frame
        return self.draw_interface(frame)

    def analyze_detections(self, results):
        if not results[0].boxes:
            return None

        for box in results[0].boxes:
            x_center = (box.xyxy[0][0] + box.xyxy[0][2]) / 2
            detection_area_width = self.frame_width - 2 * self.fov_reduction
            section_width = detection_area_width // 3

            if x_center < section_width:
                return "move_right"
            elif x_center > 2 * section_width:
                return "move_left"
        return None

    def speak_command(self):
        if datetime.now() - self.last_command_time > self.command_cooldown:
            self.last_command_time = datetime.now()
            threading.Thread(target=self._speak, args=(self.current_command,)).start()

    def _speak(self, command):
        self.engine.say(command)
        self.engine.runAndWait()

    def draw_interface(self, frame):
        # Draw detection boundaries
        cv2.rectangle(frame,
                      (self.fov_reduction, 0),
                      (self.frame_width - self.fov_reduction, self.frame_height),
                      (0, 255, 0), 2)

        # Draw navigation zones
        left_boundary = self.fov_reduction + (self.frame_width - 2 * self.fov_reduction) // 3
        right_boundary = self.fov_reduction + 2 * (self.frame_width - 2 * self.fov_reduction) // 3
        cv2.line(frame, (left_boundary, 0), (left_boundary, self.frame_height), (0, 255, 0), 1)
        cv2.line(frame, (right_boundary, 0), (right_boundary, self.frame_height), (0, 255, 0), 1)

        return frame

    def cleanup(self):
        if self.cap.isOpened():
            self.cap.release()
        self.engine.stop()


if __name__ == "__main__":
    root = tk.Tk()
    app = CraterNavigationApp(root)
    root.mainloop()
