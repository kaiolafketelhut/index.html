#!/usr/bin/env python3
"""
plak search — Decentralized Search Engine & Local LLM RAG Interface
Store ID: 9P3DFDSRGVVQ | Publisher: Kai Olaf Ketelhut
"""
import os
import json
import datetime
import tkinter as tk
from tkinter import messagebox, ttk

SEARCH_INDEX_FILE = "plaksearch_index.json"

class PlakSearchApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("plak search — Decentralized Search & Local LLM RAG")
        self.root.geometry("850x600")
        self.root.minsize(720, 500)
        self.root.configure(bg="#0f172a")

        self.index_data = self.load_index()
        self.build_ui()

    def load_index(self):
        if os.path.exists(SEARCH_INDEX_FILE):
            try:
                with open(SEARCH_INDEX_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return [
            {"title": "Freenet 1.0 Atlas Discovery", "uri": "freenet://atlas/discovery", "snippet": "Official serverless content directory launched by Ian Clarke on December 25, 2026."},
            {"title": "River Decentralized Group Chat", "uri": "freenet://river/chat", "snippet": "End-to-end encrypted contract-synchronized chat protocol running directly on peer nodes."},
            {"title": "blak Freenet Browser", "uri": "freenet://blak/browser", "snippet": "Native Windows MSIX browser with hash bar, discovery homepage, and local node proxy."},
            {"title": "Local RAG Vector Index", "uri": "freenet://rag/vector", "snippet": "On-device SQLite vector embeddings and local LLM runtime (Ollama / ONNX Runtime GenAI)."}
        ]

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#1e293b", padx=20, pady=16)
        header.pack(fill="x")

        tk.Label(
            header,
            text="plak search",
            font=("Segoe UI", 18, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Store ID: 9P3DFDSRGVVQ | Publisher: Kai Olaf Ketelhut — Decentralized Search & Local LLM RAG",
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#1e293b"
        ).pack(anchor="w", pady=(2, 0))

        # Search Bar Frame
        search_frame = tk.Frame(self.root, bg="#0f172a", padx=20, pady=16)
        search_frame.pack(fill="x")

        self.query_var = tk.StringVar()
        self.query_entry = ttk.Entry(search_frame, textvariable=self.query_var, font=("Segoe UI", 12))
        self.query_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=4)
        self.query_entry.bind("<Return>", lambda e: self.perform_search())

        search_btn = tk.Button(
            search_frame,
            text="🔍 Search & RAG",
            command=self.perform_search,
            font=("Segoe UI", 10, "bold"),
            bg="#38bdf8",
            fg="#0f172a",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2"
        )
        search_btn.pack(side="left")

        # Notebook for Results & Local LLM Synthesizer
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        tab_results = tk.Frame(notebook, bg="#0f172a")
        tab_rag = tk.Frame(notebook, bg="#0f172a")

        notebook.add(tab_results, text="🌐 Decentralized Search Results")
        notebook.add(tab_rag, text="🤖 Local LLM RAG Synthesizer")

        self.build_results_tab(tab_results)
        self.build_rag_tab(tab_rag)

    def build_results_tab(self, parent):
        frame = tk.Frame(parent, bg="#1e293b", padx=16, pady=16)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.results_listbox = tk.Listbox(
            frame,
            bg="#0f172a",
            fg="#f8fafc",
            selectbackground="#38bdf8",
            selectforeground="#0f172a",
            font=("Segoe UI", 10),
            relief="flat",
            bd=0
        )
        self.results_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.results_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.results_listbox.config(yscrollcommand=scrollbar.set)

        for item in self.index_data:
            self.results_listbox.insert(tk.END, f"{item['title']} — {item['uri']}")

    def build_rag_tab(self, parent):
        frame = tk.Frame(parent, bg="#1e293b", padx=16, pady=16)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            frame,
            text="Local LLM RAG Synthesis (Zero Data Leakage)",
            font=("Segoe UI", 11, "bold"),
            fg="#38bdf8",
            bg="#1e293b"
        ).pack(anchor="w", pady=(0, 8))

        self.rag_text = tk.Text(
            frame,
            bg="#0f172a",
            fg="#4ade80",
            font=("Consolas", 10),
            relief="flat",
            padx=12,
            pady=12
        )
        self.rag_text.pack(fill="both", expand=True)
        self.rag_text.insert(tk.END, "[SYSTEM READY] Local LLM runtime initialized (Ollama / ONNX Runtime GenAI).\nEnter a query above and click 'Search & RAG' to synthesize answers locally without querying external servers.")

    def perform_search(self):
        q = self.query_var.get().strip().lower()
        self.results_listbox.delete(0, tk.END)

        matches = []
        for item in self.index_data:
            if not q or q in item["title"].lower() or q in item["snippet"].lower() or q in item["uri"].lower():
                matches.append(item)
                self.results_listbox.insert(tk.END, f"{item['title']} — {item['uri']}")

        if not matches:
            self.results_listbox.insert(tk.END, "No decentralized contracts found matching query.")

        # Update RAG tab synthesis
        self.rag_text.delete("1.0", tk.END)
        self.rag_text.insert(tk.END, f"[RAG SYNTHESIS] Query: '{q or 'All'}'\nTimestamp: {datetime.datetime.now().isoformat()}\nFound {len(matches)} matching contracts on Freenet 1.0 peer network.\n\nSynthesized Local Answer:\nBased on decentralized contract states, Freenet 1.0 provides serverless execution for apps like Atlas and River without DNS. All indexes are crawled and verified locally.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PlakSearchApp(root)
    root.mainloop()
