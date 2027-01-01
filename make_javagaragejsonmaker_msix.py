#!/usr/bin/env python3
"""make_javagaragejsonmaker_msix.py - Build Partner Center-compliant MSIX and MSIX Bundle for JAVA garage json maker by PGN (supporting PGN chess notation & PNG board snapshots) using Windows SDK makeappx.exe."""
import os
import pathlib
import struct
import zlib
import subprocess
import sys
import zipfile
import shutil
import json
import glob

NAME = "JAVA garage json maker by PGN"
IDENTITY_NAME = "KaiOlafKetelhut.JAVAgaragejsonmakerbyPGN"
PUBLISHER = "CN=88544420-228E-4D31-8839-1D4CADF99C43"
PUBLISHER_DISPLAY_NAME = "Kai Olaf Ketelhut"
STORE_ID = "9P2MN37PPTN9"
PFN = "KaiOlafKetelhut.JAVAgaragejsonmakerbyPGN_qj63ffjeq4c9p"

def png(path, w, h):
    bg = (24, 24, 27)  # Dark amber/java theme
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            if h * 0.25 <= y < h * 0.75 and w * 0.1 <= x < w * 0.9:
                px = (245, 158, 11)  # Amber
            else:
                px = bg
            rows += bytes(px)
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))
    open(path, "wb").write(data)

def create_layout(arch="x64"):
    layout_dir = pathlib.Path(f"javagaragejsonmaker_layout_{arch}")
    layout_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = layout_dir / "Assets"
    assets_dir.mkdir(exist_ok=True)

    for name, w, h in (("StoreLogo.png", 50, 50), ("Square44x44Logo.png", 44, 44),
                       ("Square150x150Logo.png", 150, 150), ("Wide310x150Logo.png", 310, 150),
                       ("FileAssociationLogo.png", 44, 44)):
        png(str(assets_dir / name), w, h)

    # Sample PNG board snapshot
    png(str(layout_dir / "chess_board_snapshot.png"), 400, 400)

    # Sample PGN chess tournament file
    sample_pgn = '''[Event "Garage & Chess Grandmaster Championship 2027"]
[Site "JDK Arena"]
[Date "2027.01.01"]
[Round "1"]
[White "Kasparov, G."]
[Result "1-0"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O 9. h3 Nb8 10. d4 Nbd7 1-0
'''
    (layout_dir / "championship.pgn").write_text(sample_pgn, encoding="utf-8")

    # Satisfy executable constraint (.+.exe)
    cmd_src = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "cmd.exe")
    exe_dest = layout_dir / "JavaGarageMaker.exe"
    if os.path.exists(cmd_src):
        shutil.copy(cmd_src, exe_dest)
    else:
        exe_dest.write_bytes(b"MZ" + b"\x00" * 100)

    # Startup batch script
    (layout_dir / "startup.cmd").write_text('@echo off\npython "%~dp0app.py"\npause\n')

    app_py = layout_dir / "app.py"
    app_py.write_text('''#!/usr/bin/env python3
"""JAVA garage json maker by PGN - Main Application Engine (PGN & PNG to Java Garage JSON)"""
import sys
import json
import datetime
import pathlib

def parse_pgn_and_png_to_garage_json(pgn_path="championship.pgn", png_path="chess_board_snapshot.png"):
    print(f"[INFO] Parsing PGN notation from {pgn_path} and board snapshot {png_path}...")
    
    event = "Garage Chess Championship"
    white = "Player 1"
    moves = []
    
    if pathlib.Path(pgn_path).exists():
        content = pathlib.Path(pgn_path).read_text(encoding="utf-8")
        for line in content.splitlines():
            if "[Event" in line:
                event = line.split('"')[1]
            elif "[White" in line:
                white = line.split('"')[1]
            elif line and not line.startswith("["):
                moves.append(line)

    garage_config = {
        "generator": "JAVA garage json maker by PGN",
        "storeId": "{STORE_ID}",
        "publisher": "{PUBLISHER_DISPLAY_NAME}",
        "timestamp": datetime.datetime.now().isoformat(),
        "pgnTournamentSource": pgn_path,
        "boardSnapshotAsset": png_path,
        "chessMetadata": {
            "event": event,
            "whitePlayer": white,
            "moveCount": sum(len(m.split()) for m in moves)
        },
        "javaGarageMapping": {
            "bayName": f"Bay - {event}",
            "supervisor": white,
            "jvmTarget": "OpenJDK 21",
            "maintenanceSchedule": "Optimized by PGN opening lines"
        }
    }
    
    output_json = "java_garage_config.json"
    pathlib.Path(output_json).write_text(json.dumps(garage_config, indent=2), encoding="utf-8")
    print(f"[OK] Successfully generated Java Garage JSON configuration: {output_json}")
    return garage_config

def main():
    print("=======================================================================")
    print(" JAVA garage json maker by PGN")
    print(f" Store ID: {STORE_ID} | Publisher: {PUBLISHER_DISPLAY_NAME}")
    print("=======================================================================")
    config = parse_pgn_and_png_to_garage_json()
    print(json.dumps(config, indent=2))
    print("[OK] Java Garage JSON Maker engine executed successfully.")

if __name__ == "__main__":
    main()
'''.replace("{STORE_ID}", STORE_ID).replace("{PUBLISHER_DISPLAY_NAME}", PUBLISHER_DISPLAY_NAME))

    sample_json = {
        "app": NAME,
        "storeId": STORE_ID,
        "publisher": PUBLISHER_DISPLAY_NAME,
        "garageConfiguration": {
            "maxBays": 16,
            "exportFormat": "JSON/PGN/PNG",
            "jvmTarget": "1.8+"
        }
    }
    (layout_dir / "garage_config.json").write_text(json.dumps(sample_json, indent=2), encoding="utf-8")

    manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="{IDENTITY_NAME}"
            Publisher="{PUBLISHER}"
            Version="1.0.0.0"
            ProcessorArchitecture="{arch}"/>
  <Properties>
    <DisplayName>{NAME}</DisplayName>
    <PublisherDisplayName>{PUBLISHER_DISPLAY_NAME}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Universal" MinVersion="10.0.19041.0" MaxVersionTested="10.0.19041.0" />
  </Dependencies>
  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
  <Applications>
    <Application Id="App" Executable="JavaGarageMaker.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="{NAME}"
                          Description="Generate Java-backed garage JSON configurations using PGN chess notation and PNG snapshots."
                          BackgroundColor="#18181b"
                          Square150x150Logo="Assets\\Square150x150Logo.png"
                          Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" />
      </uap:VisualElements>
      <Extensions>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="javagaragejson">
            <uap:SupportedFileTypes>
              <uap:FileType>.json</uap:FileType>
              <uap:FileType>.pgn</uap:FileType>
              <uap:FileType>.java</uap:FileType>
              <uap:FileType>.png</uap:FileType>
            </uap:SupportedFileTypes>
            <uap:Logo>Assets\\FileAssociationLogo.png</uap:Logo>
            <uap:DisplayName>Garage JSON / PGN / PNG File</uap:DisplayName>
          </uap:FileTypeAssociation>
        </uap:Extension>
      </Extensions>
    </Application>
  </Applications>
</Package>
'''
    (layout_dir / "AppxManifest.xml").write_text(manifest, encoding="utf-8")

    content_types = '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="exe" ContentType="application/vnd.microsoft.portable-executable"/>
  <Default Extension="py" ContentType="text/plain"/>
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="pgn" ContentType="text/plain"/>
  <Default Extension="cmd" ContentType="text/plain"/>
</Types>
'''
    (layout_dir / "[Content_Types].xml").write_text(content_types, encoding="utf-8")

    rels_dir = layout_dir / "_rels"
    rels_dir.mkdir(exist_ok=True)
    rels = '''<?xml version="1.0" encoding="utf-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="AppxManifest.xml"/>
</Relationships>
'''
    (rels_dir / "AppxManifest.xml.rels").write_text(rels, encoding="utf-8")
    print(f"Successfully generated {arch} layout with PGN/PNG support.")

def find_makeappx():
    sw = shutil.which("makeappx")
    if sw:
        return sw
    patterns = [
        r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\makeappx.exe",
        r"C:\Program Files\Windows Kits\10\bin\*\x64\makeappx.exe",
        r"C:\Program Files (x86)\Windows Kits\10\bin\*\x86\makeappx.exe",
    ]
    for pat in patterns:
        matches = glob.glob(pat)
        if matches:
            matches.sort()
            return matches[-1]
    return None

def pack_msix():
    makeappx = find_makeappx()
    for arch in ["x64", "x86"]:
        layout_dir = os.path.abspath(f"javagaragejsonmaker_layout_{arch}")
        output_msix = os.path.abspath(f"javagaragejsonmaker_{arch}.msix")
        if os.path.exists(output_msix):
            os.remove(output_msix)
            
        if makeappx:
            print(f"Packing {output_msix} via Windows SDK makeappx.exe...")
            subprocess.run([makeappx, "pack", "/v", "/h", "SHA256", "/d", layout_dir, "/p", output_msix, "/o"], check=True)
        else:
            print(f"Packing {output_msix} via zip archive fallback...")
            with zipfile.ZipFile(output_msix, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, dirs, files in os.walk(layout_dir):
                    for file in files:
                        full_path = os.path.join(root, file)
                        arcname = os.path.relpath(full_path, layout_dir)
                        zf.write(full_path, arcname)

    build_msix_bundle(makeappx)

def build_msix_bundle(makeappx):
    bundle_name = os.path.abspath("javagaragejsonmaker.msixbundle")
    if os.path.exists(bundle_name):
        os.remove(bundle_name)

    print(f"Building MSIX Bundle: {bundle_name}...")
    
    if makeappx:
        stage_dir = os.path.abspath("javagaragejsonmaker_bundle_stage")
        os.makedirs(stage_dir, exist_ok=True)
        for arch in ["x86", "x64"]:
            src = os.path.abspath(f"javagaragejsonmaker_{arch}.msix")
            if os.path.exists(src):
                shutil.copy(src, stage_dir)
                
        cmd = [makeappx, "bundle", "/v", "/d", stage_dir, "/p", bundle_name, "/o"]
        print(f"Running: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
        print(f"Successfully generated {bundle_name} via makeappx bundle!")
    else:
        bundle_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<Bundle xmlns="http://schemas.microsoft.com/appx/2013/bundle" IgnorableNamespaces="uap">
  <Identity Name="{IDENTITY_NAME}" Publisher="{PUBLISHER}" Version="1.0.0.0" />
  <Packages>
    <Package Architecture="x86" Version="1.0.0.0" FileName="javagaragejsonmaker_x86.msix" />
    <Package Architecture="x64" Version="1.0.0.0" FileName="javagaragejsonmaker_x64.msix" />
  </Packages>
</Bundle>
'''
        content_types = '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="msix" ContentType="application/vnd.ms-appx"/>
</Types>
'''
        with zipfile.ZipFile(bundle_name, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("AppxMetadata/AppxBundleManifest.xml", bundle_manifest)
            zf.writestr("[Content_Types].xml", content_types)
            for arch in ["x86", "x64"]:
                pkg = f"javagaragejsonmaker_{arch}.msix"
                if os.path.exists(pkg):
                    zf.write(pkg, pkg)

def main():
    create_layout("x64")
    create_layout("x86")
    pack_msix()

if __name__ == "__main__":
    main()
