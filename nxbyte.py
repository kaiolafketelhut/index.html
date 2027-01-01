import ctypes
import json
import platform
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import winreg

# Windows IsProcessorFeaturePresent constants
PF_PAE_ENABLED = 9
PF_NX_ENABLED = 12
PF_SSE3_INSTRUCTIONS_AVAILABLE = 13
PF_SSE4_1_INSTRUCTIONS_AVAILABLE = 37
PF_SSE4_2_INSTRUCTIONS_AVAILABLE = 38
PF_AVX_INSTRUCTIONS_AVAILABLE = 39
PF_AVX2_INSTRUCTIONS_AVAILABLE = 40


def is_feature_present(feature_id: int) -> bool:
    try:
        return bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(feature_id))
    except Exception:
        return False


def get_cpu_brand_string() -> str:
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
        )
        name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
        winreg.CloseKey(key)
        return name.strip()
    except Exception:
        return platform.processor() or "Unknown Processor"


def get_popcnt_support(sse42_supported: bool) -> bool:
    # POPCNT was introduced alongside SSE4.2 on Intel Nehalem and AMD Barcelona (SSE4a).
    # Checking via PowerShell/WMI or SSE4.2 correlation ensures safe read-only detection without raw shellcode.
    if sse42_supported:
        return True
    try:
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            "(Get-CimInstance Win32_Processor).Caption",
        ]
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
        # AMD Family 10h+ (Phenom/Barcelona) supports POPCNT even without SSE4.2
        if "Family 16" in out or "Family 17" in out or "Family 18" in out or "Family 20" in out or "Family 21" in out or "Family 22" in out or "Family 23" in out or "Family 25" in out:
            return True
    except Exception:
        pass
    return False


def collect_diagnostics() -> dict:
    cpu_name = get_cpu_brand_string()
    arch = platform.machine()
    os_ver = f"{platform.system()} {platform.release()} (Build {platform.version()})"

    nx_bit = is_feature_present(PF_NX_ENABLED)
    pae = is_feature_present(PF_PAE_ENABLED)
    sse3 = is_feature_present(PF_SSE3_INSTRUCTIONS_AVAILABLE)
    sse41 = is_feature_present(PF_SSE4_1_INSTRUCTIONS_AVAILABLE)
    sse42 = is_feature_present(PF_SSE4_2_INSTRUCTIONS_AVAILABLE)
    popcnt = get_popcnt_support(sse42)
    avx = is_feature_present(PF_AVX_INSTRUCTIONS_AVAILABLE)
    avx2 = is_feature_present(PF_AVX2_INSTRUCTIONS_AVAILABLE)

    win11_24h2_ready = nx_bit and sse42 and popcnt and ("64" in arch or arch.lower() == "amd64")

    return {
        "cpu_name": cpu_name,
        "architecture": arch,
        "os": os_ver,
        "features": {
            "NX / XD Bit (No-Execute)": nx_bit,
            "PAE (Physical Address Extension)": pae,
            "POPCNT Instruction": popcnt,
            "SSE3 Instruction Set": sse3,
            "SSE4.1 Instruction Set": sse41,
            "SSE4.2 Instruction Set": sse42,
            "AVX Instruction Set": avx,
            "AVX2 Instruction Set": avx2,
        },
        "win11_24h2_native_instructions": win11_24h2_ready,
    }


class NxByteApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("nx byte — CPU & NX Instruction Diagnostics")
        self.root.geometry("540x500")
        self.root.resizable(False, False)
        self.root.configure(bg="#121417")

        self.data = collect_diagnostics()
        self.build_ui()

    def build_ui(self):
        bg = "#121417"
        card_bg = "#1c2026"
        fg = "#f0f4f8"
        muted = "#9aa5b1"
        accent = "#38bdf8"

        header = tk.Frame(self.root, bg=bg, pady=14, padx=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text="nx byte",
            font=("Segoe UI", 18, "bold"),
            fg=accent,
            bg=bg,
        ).pack(anchor="w")

        tk.Label(
            header,
            text=self.data["cpu_name"],
            font=("Segoe UI", 10, "bold"),
            fg=fg,
            bg=bg,
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            header,
            text=f"Architecture: {self.data['architecture']}  |  {self.data['os']}",
            font=("Segoe UI", 9),
            fg=muted,
            bg=bg,
        ).pack(anchor="w")

        # Status Banner
        ready = self.data["win11_24h2_native_instructions"]
        banner_bg = "#132e21" if ready else "#331b1b"
        banner_fg = "#4ade80" if ready else "#f87171"
        banner_text = (
            "PASS: CPU natively supports NX, POPCNT & SSE4.2 (Windows 11 24H2+ ready)"
            if ready
            else "NOTICE: Missing critical instructions (NX, POPCNT, or SSE4.2)"
        )

        banner = tk.Frame(self.root, bg=banner_bg, padx=14, pady=10)
        banner.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(
            banner,
            text=banner_text,
            font=("Segoe UI", 9, "bold"),
            fg=banner_fg,
            bg=banner_bg,
            wraplength=470,
            justify="left",
        ).pack(anchor="w")

        # Feature Table Card
        card = tk.Frame(self.root, bg=card_bg, padx=16, pady=10)
        card.pack(fill="both", expand=True, padx=20)

        for feat, supported in self.data["features"].items():
            row = tk.Frame(card, bg=card_bg, pady=5)
            row.pack(fill="x")

            tk.Label(
                row,
                text=feat,
                font=("Segoe UI", 10),
                fg=fg,
                bg=card_bg,
            ).pack(side="left")

            badge_text = "SUPPORTED" if supported else "MISSING"
            badge_fg = "#4ade80" if supported else "#f87171"

            tk.Label(
                row,
                text=badge_text,
                font=("Consolas", 10, "bold"),
                fg=badge_fg,
                bg=card_bg,
            ).pack(side="right")

        # Footer Buttons
        footer = tk.Frame(self.root, bg=bg, pady=14, padx=20)
        footer.pack(fill="x")

        tk.Button(
            footer,
            text="Copy Report",
            command=self.copy_report,
            font=("Segoe UI", 9, "bold"),
            bg="#262c36",
            fg=fg,
            activebackground="#323a47",
            activeforeground=fg,
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="left")

        tk.Button(
            footer,
            text="Export JSON",
            command=self.export_json,
            font=("Segoe UI", 9, "bold"),
            bg=accent,
            fg="#0f172a",
            activebackground="#7dd3fc",
            activeforeground="#0f172a",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="right")

    def copy_report(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(json.dumps(self.data, indent=2))
        messagebox.showinfo("nx byte", "Hardware report copied to clipboard.")

    def export_json(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="nxbyte_cpu_report.json",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
            messagebox.showinfo("nx byte", f"Saved report to:\n{path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = NxByteApp(root)
    root.mainloop()
