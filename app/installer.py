#!/usr/bin/env python3
import os
import platform
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

APP_NAME = "VLC Offline Setup"
ORANGE = "#ff8c24"
DARK = "#17191f"
PANEL = "#222630"
TEXT = "#f4f5f7"
MUTED = "#aeb5c2"
GREEN = "#39c783"

def app_root():
    appdir = os.environ.get("APPDIR")
    if appdir:
        return Path(appdir)
    return Path(__file__).resolve().parent.parent

def get_repo():
    return app_root() / "usr" / "share" / "vlc-offline-setup" / "repo"

def get_installer_script():
    return app_root() / "usr" / "bin" / "install-vlc.sh"

def system_arch():
    try:
        return subprocess.check_output(["dpkg", "--print-architecture"], text=True).strip()
    except Exception:
        return "unknown"

def ubuntu_version():
    try:
        for line in Path("/etc/os-release").read_text().splitlines():
            if line.startswith("VERSION_ID="):
                return line.split("=", 1)[1].strip().strip('"')
    except Exception:
        pass
    return "unknown"

class Installer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("620x470")
        self.minsize(560, 430)
        self.configure(bg=DARK)
        self.resizable(True, True)
        self._center()
        self._build()

    def _center(self):
        self.update_idletasks()
        w, h = 620, 470
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _label(self, parent, text, size=11, color=TEXT, bold=False):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=("DejaVu Sans", size, "bold" if bold else "normal"))

    def _build(self):
        header = tk.Frame(self, bg=PANEL, height=112)
        header.pack(fill="x")
        header.pack_propagate(False)
        icon = tk.Canvas(header, width=68, height=78, bg=PANEL, highlightthickness=0)
        icon.pack(side="left", padx=(24, 16), pady=16)
        # Simple traffic-cone-inspired mark, not a replacement for the official VLC logo.
        icon.create_polygon(34, 7, 19, 66, 49, 66, fill=ORANGE, outline="")
        icon.create_rectangle(20, 47, 48, 53, fill="#ffffff", outline="")
        icon.create_rectangle(16, 65, 52, 72, fill=ORANGE, outline="")
        titlebox = tk.Frame(header, bg=PANEL)
        titlebox.pack(side="left", fill="y", pady=24)
        self._label(titlebox, "VLC Media Player", 20, TEXT, True).pack(anchor="w")
        self._label(titlebox, "OFFLINE SETUP WIZARD", 9, MUTED, True).pack(anchor="w", pady=(5, 0))

        body = tk.Frame(self, bg=DARK)
        body.pack(fill="both", expand=True, padx=30, pady=24)
        self._label(body, "Welcome to VLC Setup", 19, TEXT, True).pack(anchor="w")
        self._label(body, "Install VLC Media Player using the packages bundled in this installer.",
                    10, MUTED).pack(anchor="w", pady=(8, 18))

        info = tk.Frame(body, bg=PANEL, padx=18, pady=14)
        info.pack(fill="x")
        rows = [
            ("Operating system", f"Ubuntu {ubuntu_version()}"),
            ("System architecture", system_arch()),
            ("Installation type", "Offline package installation"),
            ("Internet connection", "Not required"),
        ]
        for name, value in rows:
            line = tk.Frame(info, bg=PANEL)
            line.pack(fill="x", pady=5)
            self._label(line, name, 10, MUTED).pack(side="left")
            self._label(line, value, 10, TEXT, True).pack(side="right")

        self.status = tk.StringVar(value="Ready to install")
        self.progress = tk.DoubleVar(value=0)
        self._label(body, "Installation", 10, TEXT, True).pack(anchor="w", pady=(18, 6))
        self.status_label = tk.Label(body, textvariable=self.status, bg=DARK, fg=MUTED,
                                     font=("DejaVu Sans", 9), anchor="w")
        self.status_label.pack(fill="x")
        self.bar = tk.Canvas(body, height=8, bg="#343945", highlightthickness=0)
        self.bar.pack(fill="x", pady=(8, 0))
        self.bar.bind("<Configure>", lambda e: self._draw_bar())

        footer = tk.Frame(self, bg=PANEL, height=72)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        self.install_btn = tk.Button(footer, text="Install VLC", command=self.start_install,
                                     bg=ORANGE, fg="#17191f", activebackground="#ffa64d",
                                     activeforeground="#17191f", relief="flat",
                                     font=("DejaVu Sans", 10, "bold"), padx=24, pady=11,
                                     cursor="hand2")
        self.install_btn.pack(side="right", padx=24, pady=16)
        self.close_btn = tk.Button(footer, text="Close", command=self.destroy,
                                  bg="#343945", fg=TEXT, activebackground="#424957",
                                  relief="flat", font=("DejaVu Sans", 10), padx=20, pady=11)
        self.close_btn.pack(side="right", pady=16)

    def _draw_bar(self):
        self.bar.delete("all")
        width = self.bar.winfo_width()
        if width > 1:
            self.bar.create_rectangle(0, 0, width * self.progress.get() / 100, 8,
                                      fill=GREEN, outline="")

    def set_status(self, message, progress=None):
        self.status.set(message)
        if progress is not None:
            self.progress.set(progress)
            self._draw_bar()

    def start_install(self):
        repo = get_repo()
        script = get_installer_script()
        if not repo.is_dir() or not (repo / "Packages.gz").exists() or not script.exists():
            messagebox.showerror(APP_NAME, "The offline package files are missing or damaged.")
            return
        if ubuntu_version() != "24.04":
            messagebox.showerror(APP_NAME, "This installer is built for Ubuntu 24.04 LTS only.")
            return
        expected = "amd64" if platform.machine().lower() in ("x86_64", "amd64") else "arm64"
        actual = system_arch()
        if actual != expected:
            messagebox.showerror(APP_NAME, f"Architecture mismatch. Detected {actual}; expected {expected}.")
            return
        if not messagebox.askyesno(APP_NAME, "Install VLC Media Player now?\n\nAdministrator authorization will be requested. No internet connection is needed."):
            return
        self.install_btn.configure(state="disabled")
        self.close_btn.configure(state="disabled")
        self.set_status("Waiting for administrator authorization…", 8)
        threading.Thread(target=self._run_install, args=(str(script), str(repo)), daemon=True).start()

    def _run_install(self, script, repo):
        try:
            proc = subprocess.Popen(
                ["pkexec", "/bin/bash", script, repo],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
            )
            for line in proc.stdout:
                clean = line.strip()
                if clean:
                    self.after(0, self.set_status, clean[:95], None)
            code = proc.wait()
            if code == 0:
                self.after(0, self.set_status, "VLC installed successfully!", 100)
                self.after(0, lambda: messagebox.showinfo(APP_NAME, "VLC has been installed successfully."))
            else:
                self.after(0, self.set_status, "Installation failed. See the error details.", None)
                self.after(0, lambda: messagebox.showerror(APP_NAME, f"Installer exited with code {code}."))
        except FileNotFoundError:
            self.after(0, self.set_status, "PolicyKit (pkexec) is not available.", None)
            self.after(0, lambda: messagebox.showerror(APP_NAME, "pkexec was not found. Install/enable PolicyKit on Ubuntu and try again."))
        except Exception as exc:
            self.after(0, self.set_status, "Unexpected installation error.", None)
            self.after(0, lambda: messagebox.showerror(APP_NAME, str(exc)))
        finally:
            self.after(0, lambda: self.install_btn.configure(state="normal"))
            self.after(0, lambda: self.close_btn.configure(state="normal"))

if __name__ == "__main__":
    Installer().mainloop()
