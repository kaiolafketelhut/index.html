#!/usr/bin/env python3
"""
Tablesabacus — Advanced Unit Conversion Tool & Multi-Language Low-Level Hello World Engine
Store ID: 9P61Z3LJVQX0 | Publisher: Kai Olaf Ketelhut
"""
import os
import json
import datetime
import tkinter as tk
from tkinter import messagebox, ttk

LOG_FILE = "tablesabacus_changelog.json"

LANGUAGES = {
    "C": "#include <stdio.h>\nint main() { printf(\"Hello, World! (Low-Level C)\\n\"); return 0; }",
    "Assembly (x86_64)": "global _start\nsection .text\n_start:\n    mov rax, 1\n    mov rdi, 1\n    lea rsi, [rel msg]\n    mov rdx, 13\n    syscall\n    mov rax, 60\n    xor rdi, rdi\n    syscall\nsection .rodata\nmsg: db 'Hello, World!', 10",
    "Rust": "fn main() {\n    println!(\"Hello, World! (Safe Systems Rust)\");\n}",
    "Python": "print('Hello, World! (Dynamic Python Runtime)')",
    "Go": "package main\nimport \"fmt\"\nfunc main() {\n    fmt.Println(\"Hello, World! (Golang Runtime)\")\n}",
    "JavaScript (Node)": "console.log('Hello, World! (V8 Engine)');"
}

UNIT_CATEGORIES = {
    "Length": {
        "Meters": 1.0,
        "Kilometers": 1000.0,
        "Centimeters": 0.01,
        "Millimeters": 0.001,
        "Miles": 1609.34,
        "Feet": 0.3048,
        "Inches": 0.0254
    },
    "Weight / Mass": {
        "Kilograms": 1.0,
        "Grams": 0.001,
        "Milligrams": 0.000001,
        "Pounds": 0.453592,
        "Ounces": 0.0283495
    },
    "Data Storage": {
        "Bytes": 1.0,
        "Kilobytes": 1024.0,
        "Megabytes": 1024**2,
        "Gigabytes": 1024**3,
        "Terabytes": 1024**4
    }
}

class TablesabacusApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tablesabacus — Unit Conversion & Multi-Language Engine")
        self.root.geometry("720x560")
        self.root.minsize(680, 520)
        self.root.configure(bg="#0f172a")

        self.current_lang = "C"
        self.changelog = []
        self.load_changelog()

        self.build_ui()
        self.log_interaction("AppInitialized", {"language": self.current_lang})

    def load_changelog(self):
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    self.changelog = json.load(f)
            except Exception:
                self.changelog = []

    def save_changelog(self):
        try:
            with open(LOG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.changelog, f, indent=2)
        except Exception as e:
            print(f"[ERROR] Failed to save changelog: {e}")

    def log_interaction(self, action: str, details: dict):
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "action": action,
            "details": details
        }
        self.changelog.append(entry)
        self.save_changelog()
        if hasattr(self, "log_text"):
            self.log_text.insert(tk.END, f"[{entry['timestamp'][:19]}] {action}: {details}\n")
            self.log_text.see(tk.END)

    def build_ui(self):
        # Top Header & Language Selector
        header = tk.Frame(self.root, bg="#1e293b", padx=16, pady=12)
        header.pack(fill="x")

        title_frame = tk.Frame(header, bg="#1e293b")
        title_frame.pack(side="left")

        tk.Label(
            title_frame,
            text="Tablesabacus",
            font=("Segoe UI", 16, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="Store ID: 9P61Z3LJVQX0 | Publisher: Kai Olaf Ketelhut",
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#1e293b"
        ).pack(anchor="w")

        lang_frame = tk.Frame(header, bg="#1e293b")
        lang_frame.pack(side="right")

        tk.Label(
            lang_frame,
            text="Language / Hello World:",
            font=("Segoe UI", 9, "bold"),
            fg="#e2e8f0",
            bg="#1e293b"
        ).pack(side="left", padx=(0, 6))

        self.lang_var = tk.StringVar(value=self.current_lang)
        lang_cb = ttk.Combobox(
            lang_frame,
            textvariable=self.lang_var,
            values=list(LANGUAGES.keys()),
            state="readonly",
            width=18
        )
        lang_cb.pack(side="left")
        lang_cb.bind("<<ComboboxSelected>>", self.on_language_change)

        # Main Notebook (Tabs)
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=16, pady=16)

        tab_converter = tk.Frame(notebook, bg="#0f172a")
        tab_hello = tk.Frame(notebook, bg="#0f172a")
        tab_audit = tk.Frame(notebook, bg="#0f172a")

        notebook.add(tab_converter, text="⚖️ Unit Converter")
        notebook.add(tab_hello, text="💻 Hello World / Low-Level")
        notebook.add(tab_audit, text="📋 Interaction Audit Log")

        self.build_converter_tab(tab_converter)
        self.build_hello_tab(tab_hello)
        self.build_audit_tab(tab_audit)

    def build_converter_tab(self, parent):
        frame = tk.Frame(parent, bg="#1e293b", padx=20, pady=20)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            frame,
            text="Select Category:",
            font=("Segoe UI", 10, "bold"),
            fg="#e2e8f0",
            bg="#1e293b"
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.category_var = tk.StringVar(value=list(UNIT_CATEGORIES.keys())[0])
        cat_cb = ttk.Combobox(
            frame,
            textvariable=self.category_var,
            values=list(UNIT_CATEGORIES.keys()),
            state="readonly",
            width=25
        )
        cat_cb.grid(row=0, column=1, sticky="ew", pady=5, padx=10)
        cat_cb.bind("<<ComboboxSelected>>", self.update_units)

        # From Unit
        tk.Label(frame, text="From:", font=("Segoe UI", 10, "bold"), fg="#e2e8f0", bg="#1e293b").grid(row=1, column=0, sticky="w", pady=5)
        self.from_unit_var = tk.StringVar()
        self.from_cb = ttk.Combobox(frame, textvariable=self.from_unit_var, state="readonly", width=25)
        self.from_cb.grid(row=1, column=1, sticky="ew", pady=5, padx=10)

        tk.Label(frame, text="Value:", font=("Segoe UI", 10, "bold"), fg="#e2e8f0", bg="#1e293b").grid(row=2, column=0, sticky="w", pady=5)
        self.val_entry = ttk.Entry(frame, width=27)
        self.val_entry.grid(row=2, column=1, sticky="ew", pady=5, padx=10)
        self.val_entry.insert(0, "1")

        # To Unit
        tk.Label(frame, text="To:", font=("Segoe UI", 10, "bold"), fg="#e2e8f0", bg="#1e293b").grid(row=3, column=0, sticky="w", pady=5)
        self.to_unit_var = tk.StringVar()
        self.to_cb = ttk.Combobox(frame, textvariable=self.to_unit_var, state="readonly", width=25)
        self.to_cb.grid(row=3, column=1, sticky="ew", pady=5, padx=10)

        # Result Display
        tk.Label(frame, text="Converted Result:", font=("Segoe UI", 10, "bold"), fg="#38bdf8", bg="#1e293b").grid(row=4, column=0, sticky="w", pady=15)
        self.result_label = tk.Label(frame, text="—", font=("Segoe UI", 14, "bold"), fg="#4ade80", bg="#1e293b")
        self.result_label.grid(row=4, column=1, sticky="w", pady=15, padx=10)

        convert_btn = tk.Button(
            frame,
            text="🔄 Convert Unit",
            command=self.perform_conversion,
            font=("Segoe UI", 10, "bold"),
            bg="#38bdf8",
            fg="#0f172a",
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2"
        )
        convert_btn.grid(row=5, column=1, sticky="e", pady=10, padx=10)

        self.update_units()

    def update_units(self, event=None):
        cat = self.category_var.get()
        units = list(UNIT_CATEGORIES[cat].keys())
        self.from_cb["values"] = units
        self.to_cb["values"] = units
        self.from_cb.set(units[0])
        self.to_cb.set(units[1] if len(units) > 1 else units[0])

    def perform_conversion(self):
        cat = self.category_var.get()
        from_u = self.from_unit_var.get()
        to_u = self.to_unit_var.get()
        val_str = self.val_entry.get().strip()

        try:
            val = float(val_str)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric value.")
            return

        factors = UNIT_CATEGORIES[cat]
        base_val = val * factors[from_u]
        converted = base_val / factors[to_u]

        self.result_label.config(text=f"{converted:.6g} {to_u}")
        self.log_interaction("UnitConversion", {
            "category": cat,
            "from_unit": from_u,
            "to_unit": to_u,
            "input_value": val,
            "output_value": converted
        })

    def build_hello_tab(self, parent):
        frame = tk.Frame(parent, bg="#1e293b", padx=20, pady=20)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            frame,
            text="Low-Level 'Hello World' Program Preview",
            font=("Segoe UI", 12, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        ).pack(anchor="w", pady=(0, 10))

        self.hello_text = tk.Text(
            frame,
            height=12,
            width=65,
            bg="#0f172a",
            fg="#4ade80",
            font=("Consolas", 10),
            insertbackground="white",
            relief="flat"
        )
        self.hello_text.pack(fill="both", expand=True, pady=(0, 10))
        self.update_hello_display()

    def update_hello_display(self):
        code = LANGUAGES.get(self.current_lang, "# Hello World")
        self.hello_text.delete("1.0", tk.END)
        self.hello_text.insert(tk.END, f"// Language: {self.current_lang}\n// Store ID: 9P61Z3LJVQX0 | Publisher: Kai Olaf Ketelhut\n\n" + code)

    def on_language_change(self, event=None):
        self.current_lang = self.lang_var.get()
        self.update_hello_display()
        self.log_interaction("LanguageChanged", {"new_language": self.current_lang})
        messagebox.showinfo("Tablesabacus", f"Active low-level language switched to: {self.current_lang}")

    def build_audit_tab(self, parent):
        frame = tk.Frame(parent, bg="#1e293b", padx=20, pady=20)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            frame,
            text=f"Interaction Changelog Audit File ({LOG_FILE})",
            font=("Segoe UI", 11, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        ).pack(anchor="w", pady=(0, 10))

        self.log_text = tk.Text(
            frame,
            height=14,
            width=65,
            bg="#0f172a",
            fg="#e2e8f0",
            font=("Consolas", 9),
            relief="flat"
        )
        self.log_text.pack(fill="both", expand=True, pady=(0, 10))

        for entry in self.changelog:
            self.log_text.insert(tk.END, f"[{entry['timestamp'][:19]}] {entry['action']}: {entry['details']}\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = TablesabacusApp(root)
    root.mainloop()
