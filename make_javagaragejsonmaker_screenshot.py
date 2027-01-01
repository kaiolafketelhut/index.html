#!/usr/bin/env python3
"""make_javagaragejsonmaker_screenshot.py - Generate high-resolution PNG store screenshot and HTML store page for JAVA garage json maker by PGN."""
import os
import pathlib
import struct
import zlib

def create_screenshot(output_path="javagaragejsonmaker_store_screenshot.png"):
    width, height = 1366, 768
    img_data = bytearray()
    # Dark amber/java brown and slate theme (#18181b background, #f59e0b amber accents)
    bg_color = (24, 24, 27)
    
    # Simple procedural rendering for a polished store tile / screenshot background
    for y in range(height):
        row = bytearray()
        row.append(0) # filter byte
        for x in range(width):
            # Gradient and grid aesthetic
            r = bg_color[0] + int(15 * (x / width))
            g = bg_color[1] + int(10 * (y / height))
            b = bg_color[2] + int(25 * (x / width))
            
            # Header box
            if y < 70:
                r, g, b = 39, 39, 42
            # Left panel (Garage JSON Schema)
            elif 30 <= x < 500 and 90 <= y < 738:
                r, g, b = 30, 30, 35
            # Right panel (PGN & Java Compiler Console)
            elif 520 <= x < 1336 and 90 <= y < 738:
                r, g, b = 20, 20, 25
            
            row.extend((r, g, b))
        img_data.extend(row)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(img_data), 9))
        + chunk(b"IEND", b"")
    )
    pathlib.Path(output_path).write_bytes(png_bytes)
    print(f"[OK] Generated store screenshot: {output_path}")

def create_html_page():
    html_content = """<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JAVA garage json maker by PGN — Microsoft Store</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-zinc-950 text-zinc-100 font-sans min-h-screen p-8">
    <div class="max-w-5xl mx-auto bg-zinc-900 border border-zinc-800 rounded-2xl shadow-2xl p-8">
        <div class="flex items-center justify-between border-b border-zinc-800 pb-6 mb-6">
            <div class="flex items-center space-x-4">
                <div class="w-14 h-14 rounded-xl bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center font-bold text-2xl text-white shadow-lg">☕</div>
                <div>
                    <h1 class="text-2xl font-bold text-white">JAVA garage json maker by PGN</h1>
                    <p class="text-sm text-amber-400 font-mono mt-0.5">Store ID: 9P2MN37PPTN9 • Publisher: Kai Olaf Ketelhut</p>
                </div>
            </div>
            <span class="px-3 py-1 bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-mono rounded-full">Win32 FullTrust MSIX</span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            <div class="bg-zinc-950 p-6 rounded-xl border border-zinc-800">
                <h2 class="text-lg font-semibold text-amber-400 mb-3">Garage JSON Configuration Engine</h2>
                <p class="text-sm text-zinc-300 leading-relaxed">
                    Instantly generate robust Java-backed JSON configurations for automotive garages, vehicle inventory, maintenance schedules, and PGN-indexed tournament logs. Designed for high-performance JVM execution.
                </p>
                <div class="mt-4 font-mono text-xs bg-zinc-900 p-3 rounded border border-zinc-800 text-amber-300">
                    Package Family Name: KaiOlafKetelhut.JAVAgaragejsonmakerbyPGN_qj63ffjeq4c9p
                </div>
            </div>
            <div class="bg-zinc-950 p-6 rounded-xl border border-zinc-800 flex flex-col justify-between">
                <div>
                    <h2 class="text-lg font-semibold text-amber-400 mb-3">Promotional Store Tile &amp; Assets</h2>
                    <p class="text-sm text-zinc-300">
                        Partner Center compliant MSIX bundle featuring automated Java object serialization, PGN parser integration, and local storage persistence.
                    </p>
                </div>
                <div class="mt-6 flex flex-wrap gap-3">
                    <a href="javagaragejsonmaker.msixbundle" class="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white font-semibold rounded-lg text-sm transition text-center">Download MSIX Bundle</a>
                    <a href="javagaragejsonmaker_store_screenshot.png" target="_blank" class="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-200 font-semibold rounded-lg text-sm transition text-center">View Store Screenshot</a>
                </div>
            </div>
        </div>

        <div class="bg-zinc-950 p-6 rounded-xl border border-zinc-800">
            <h3 class="text-sm font-semibold text-zinc-400 uppercase tracking-wider mb-3">Supported File Extensions &amp; Integrations</h3>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm font-mono">
                <div class="p-3 bg-zinc-900 rounded border border-zinc-800 text-amber-400">.json (Garage Config)</div>
                <div class="p-3 bg-zinc-900 rounded border border-zinc-800 text-amber-400">.java (JVM Classes)</div>
                <div class="p-3 bg-zinc-900 rounded border border-zinc-800 text-amber-400">.pgn (PGN Tournament)</div>
                <div class="p-3 bg-zinc-900 rounded border border-zinc-800 text-amber-400">.png (Board Snapshot)</div>
            </div>
        </div>
    </div>
</body>
</html>
"""
    pathlib.Path("javagaragejsonmaker_store_screenshot.html").write_text(html_content, encoding="utf-8")
    print("[OK] Generated store HTML page: javagaragejsonmaker_store_screenshot.html")

if __name__ == "__main__":
    create_screenshot()
    create_html_page()
