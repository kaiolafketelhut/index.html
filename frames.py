#!/usr/bin/env python3
"""frame's - Real-time FPS Benchmark and Frame Performance Diagnostic Tool
Store ID: 9PCPVCLGZDJ3 | Publisher: Kai Olaf Ketelhut
"""
import time
import tkinter as tk
from tkinter import messagebox, filedialog
import json
import platform
import datetime

class FrameBenchmarkApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("frame's — Real-Time FPS Benchmark & Diagnostics")
        self.root.geometry("640x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#121417")

        self.running = False
        self.frame_count = 0
        self.start_time = 0.0
        self.last_time = 0.0
        self.fps_history = []
        self.frame_times = []

        self.build_ui()

    def build_ui(self):
        bg = "#121417"
        card_bg = "#1c2026"
        fg = "#f0f4f8"
        muted = "#9aa5b1"
        accent = "#38bdf8"

        # Header
        header = tk.Frame(self.root, bg=bg, pady=12, padx=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text="frame's",
            font=("Segoe UI", 20, "bold"),
            fg=accent,
            bg=bg,
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Real-Time FPS Benchmark & Frame Stability Engine | Store ID: 9PCPVCLGZDJ3",
            font=("Segoe UI", 9),
            fg=muted,
            bg=bg,
        ).pack(anchor="w", pady=(2, 0))

        # Metrics Display Card
        metrics_card = tk.Frame(self.root, bg=card_bg, padx=16, pady=14)
        metrics_card.pack(fill="x", padx=20, pady=(0, 10))

        grid_frame = tk.Frame(metrics_card, bg=card_bg)
        grid_frame.pack(fill="x")

        self.lbl_current_fps = self.make_metric(grid_frame, "CURRENT FPS", "0.0", 0, 0, "#4ade80")
        self.lbl_avg_fps = self.make_metric(grid_frame, "AVERAGE FPS", "0.0", 0, 1, accent)
        self.lbl_low_1pct = self.make_metric(grid_frame, "1% LOW", "0.0", 0, 2, "#f87171")
        self.lbl_frame_time = self.make_metric(grid_frame, "FRAME TIME", "0.0 ms", 0, 3, fg)

        # Canvas Render Benchmark Area
        canvas_frame = tk.Frame(self.root, bg=card_bg, padx=10, pady=10)
        canvas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        tk.Label(
            canvas_frame,
            text="Render Stress Test Viewport",
            font=("Segoe UI", 9, "bold"),
            fg=muted,
            bg=card_bg,
        ).pack(anchor="w", pady=(0, 4))

        self.canvas = tk.Canvas(
            canvas_frame,
            width=560,
            height=180,
            bg="#0b0e11",
            highlightthickness=1,
            highlightbackground="#262c36",
        )
        self.canvas.pack(fill="both", expand=True)

        # Initialize test objects on canvas
        self.objects = []
        for i in range(25):
            x = (i * 22) % 540 + 10
            y = (i * 17) % 160 + 10
            dx = 3 + (i % 5)
            dy = 2 + (i % 4)
            color = ["#38bdf8", "#4ade80", "#f43f5e", "#fbbf24", "#a855f7"][i % 5]
            item = self.canvas.create_oval(x, y, x + 16, y + 16, fill=color, outline="")
            self.objects.append((item, dx, dy))

        # Controls & Footer
        footer = tk.Frame(self.root, bg=bg, pady=10, padx=20)
        footer.pack(fill="x")

        self.btn_toggle = tk.Button(
            footer,
            text="Start Benchmark",
            command=self.toggle_benchmark,
            font=("Segoe UI", 10, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            padx=16,
            pady=6,
            relief="flat",
        )
        self.btn_toggle.pack(side="left")

        tk.Button(
            footer,
            text="Export Report",
            command=self.export_report,
            font=("Segoe UI", 10, "bold"),
            bg="#262c36",
            fg=fg,
            activebackground="#323a47",
            activeforeground=fg,
            padx=16,
            pady=6,
            relief="flat",
        ).pack(side="right")

    def make_metric(self, parent, title, val, row, col, fg_color):
        f = tk.Frame(parent, bg="#1c2026", padx=8, pady=4)
        f.grid(row=row, column=col, sticky="nsew", padx=4)
        parent.grid_columnconfigure(col, weight=1)

        tk.Label(f, text=title, font=("Segoe UI", 8), fg="#9aa5b1", bg="#1c2026").pack(anchor="w")
        lbl = tk.Label(f, text=val, font=("Consolas", 14, "bold"), fg=fg_color, bg="#1c2026")
        lbl.pack(anchor="w")
        return lbl

    def toggle_benchmark(self):
        if not self.running:
            self.running = True
            self.btn_toggle.config(text="Stop Benchmark", bg="#dc2626", activebackground="#b91c1c")
            self.frame_count = 0
            self.fps_history.clear()
            self.frame_times.clear()
            self.start_time = time.time()
            self.last_time = self.start_time
            self.animate()
        else:
            self.running = False
            self.btn_toggle.config(text="Start Benchmark", bg="#2563eb", activebackground="#1d4ed8")

    def animate(self):
        if not self.running:
            return

        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        if dt > 0:
            current_fps = 1.0 / dt
            self.fps_history.append(current_fps)
            self.frame_times.append(dt * 1000.0)
            if len(self.fps_history) > 100:
                self.fps_history.pop(0)
                self.frame_times.pop(0)

            avg_fps = sum(self.fps_history) / len(self.fps_history)
            sorted_ft = sorted(self.frame_times)
            low_1pct_idx = max(0, int(len(sorted_ft) * 0.99) - 1)
            low_1pct_fps = 1000.0 / sorted_ft[low_1pct_idx] if sorted_ft and sorted_ft[low_1pct_idx] > 0 else avg_fps

            self.lbl_current_fps.config(text=f"{current_fps:.1f}")
            self.lbl_avg_fps.config(text=f"{avg_fps:.1f}")
            self.lbl_low_1pct.config(text=f"{low_1pct_fps:.1f}")
            self.lbl_frame_time.config(text=f"{dt*1000.0:.1f} ms")

        # Move canvas shapes
        for item, dx, dy in self.objects:
            self.canvas.move(item, dx, dy)
            coords = self.canvas.coords(item)
            if coords:
                x1, y1, x2, y2 = coords
                if x1 <= 0 or x2 >= 560:
                    dx = -dx
                if y1 <= 0 or y2 >= 180:
                    dy = -dy
                # Update dx, dy tuple in list
                idx = self.objects.index((item, self.objects[[o[0] for o in self.objects].index(item)][1], self.objects[[o[0] for o in self.objects].index(item)][2]))
                # Actually simpler: update in place or reassign
        
        # Simple bouncing update loop
        new_objects = []
        for item, dx, dy in self.objects:
            self.canvas.move(item, dx, dy)
            x1, y1, x2, y2 = self.canvas.coords(item)
            ndx, ndy = dx, dy
            if x1 <= 0 or x2 >= 560:
                ndx = -dx
            if y1 <= 0 or y2 >= 180:
                ndy = -dy
            new_objects.append((item, ndx, ndy))
        self.objects = new_objects

        self.root.after(16, self.animate)

    def export_report(self):
        avg = sum(self.fps_history) / len(self.fps_history) if self.fps_history else 0.0
        report = {
            "application": "frame's",
            "store_id": "9PCPVCLGZDJ3",
            "publisher": "Kai Olaf Ketelhut",
            "package_name": "KaiOlafKetelhut.frames",
            "timestamp": datetime.datetime.now().isoformat(),
            "platform": platform.platform(),
            "processor": platform.processor(),
            "average_fps": round(avg, 2),
            "sample_count": len(self.fps_history),
        }
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialfile="frames_benchmark_report.json"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
            messagebox.showinfo("Export Successful", f"Benchmark report saved to:\n{path}")

def main():
    root = tk.Tk()
    app = FrameBenchmarkApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
