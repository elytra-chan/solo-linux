#!/usr/bin/env python3
import os
import sys
import glob
import shutil
import socket
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox

class SoloLinuxDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SoloLinux - System Diagnostic & Workspace Launcher")
        self.geometry("720x520")
        self.resizable(True, True)

        # Style configuration
        style = ttk.Style(self)
        style.theme_use("clam")

        self.http_process = None

        self._create_widgets()
        self.refresh_info()

    def _create_widgets(self):
        # Header
        header_frame = ttk.Frame(self, padding=10)
        header_frame.pack(fill=tk.X)

        title_label = ttk.Label(
            header_frame,
            text="SoloLinux Live USB Dashboard",
            font=("Helvetica", 16, "bold")
        )
        title_label.pack(anchor=tk.W)

        subtitle_label = ttk.Label(
            header_frame,
            text="Python Environment Running with Root / Full Hardware Access",
            font=("Helvetica", 10, "italic")
        )
        subtitle_label.pack(anchor=tk.W)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=5)

        # Main Info Area (Text Widget)
        info_frame = ttk.Frame(self, padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True)

        self.info_text = tk.Text(
            info_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            background="#1e1e1e",
            foreground="#d4d4d4",
            insertbackground="white"
        )
        scrollbar = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Bottom Button Bar
        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill=tk.X)

        ttk.Button(btn_frame, text="Refresh Info", command=self.refresh_info).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Open Terminal", command=self.open_terminal).pack(side=tk.LEFT, padx=5)

        self.http_btn = ttk.Button(btn_frame, text="Start HTTP Server (8080)", command=self.toggle_http_server)
        self.http_btn.pack(side=tk.LEFT, padx=5)

        ttk.Button(btn_frame, text="Exit", command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def refresh_info(self):
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)

        uid = os.getuid()
        user_str = f"root (UID {uid})" if uid == 0 else f"non-root (UID {uid})"

        # Disk space in /mnt/workspace
        workspace_path = "/mnt/workspace"
        if os.path.exists(workspace_path):
            total, used, free = shutil.disk_usage(workspace_path)
            total_gb = total / (1024**3)
            free_gb = free / (1024**3)
            disk_str = f"{workspace_path} -> Free: {free_gb:.2f} GB / Total: {total_gb:.2f} GB"
        else:
            disk_str = f"{workspace_path} is NOT mounted!"

        # Network IPs
        hostname = socket.gethostname()
        ips = []
        try:
            res = subprocess.run(["ip", "-4", "-brief", "addr"], capture_output=True, text=True, timeout=3)
            if res.returncode == 0:
                ips = [line.strip() for line in res.stdout.strip().splitlines()]
        except Exception:
            pass

        if not ips:
            ips = [f"Hostname: {hostname}"]

        # Cameras
        video_devs = glob.glob("/dev/video*")
        cam_str = ", ".join(video_devs) if video_devs else "No /dev/video* devices found"

        # Audio devices
        audio_str = "No audio recording devices detected"
        try:
            res = subprocess.run(["arecord", "-l"], capture_output=True, text=True, timeout=3)
            if res.returncode == 0 and res.stdout.strip():
                lines = [line for line in res.stdout.splitlines() if line.startswith("card")]
                if lines:
                    audio_str = "\n  ".join(lines)
        except Exception:
            pass

        content = f"""============================================================
SYSTEM & HARDWARE DIAGNOSTICS
============================================================
[User Status]        : {user_str}
[Workspace Disk]     : {disk_str}
[Python Interpreter] : {sys.executable}

------------------------------------------------------------
[NETWORK INTERFACES]
"""
        for ip in ips:
            content += f"  {ip}\n"

        content += f"""
------------------------------------------------------------
[HARDWARE DEVICES]
Cameras (/dev/video*) : {cam_str}
Audio Capture Cards   :\n  {audio_str}

------------------------------------------------------------
[LOGS & WORKSPACE STATUS]
Active Script : /mnt/workspace/main.py
Logs Folder   : /mnt/workspace/logs/runner.log
============================================================
"""
        self.info_text.insert(tk.END, content)
        self.info_text.config(state=tk.DISABLED)

    def open_terminal(self):
        terms = ["x-terminal-emulator", "xterm", "openbox-terminal"]
        for term in terms:
            if shutil.which(term):
                subprocess.Popen([term])
                return
        messagebox.showinfo("Terminal", "No terminal emulator found installed.")

    def toggle_http_server(self):
        if self.http_process is None or self.http_process.poll() is not None:
            try:
                self.http_process = subprocess.Popen(
                    [sys.executable, "-m", "http.server", "8080", "--directory", "/mnt/workspace"]
                )
                self.http_btn.config(text="Stop HTTP Server (8080)")
                messagebox.showinfo("HTTP Server", "Server started on http://0.0.0.0:8080\nServing /mnt/workspace")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start HTTP server: {e}")
        else:
            self.http_process.terminate()
            self.http_process = None
            self.http_btn.config(text="Start HTTP Server (8080)")
            messagebox.showinfo("HTTP Server", "HTTP server stopped.")

if __name__ == "__main__":
    app = SoloLinuxDashboard()
    app.mainloop()
