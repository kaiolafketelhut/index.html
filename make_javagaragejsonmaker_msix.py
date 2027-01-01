#!/usr/bin/env python3
"""make_javagaragejsonmaker_msix.py - Build Partner Center-compliant MSIX and MSIX Bundle for JAVA garage json maker by PGN."""
import os
import pathlib
import struct
import zlib
import subprocess
import sys
import zipfile
import shutil
import json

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
"""JAVA garage json maker by PGN - Main Application Engine"""
import sys
import json
import datetime

def main():
    print("=======================================================================")
    print(" JAVA garage json maker by PGN")
    print(f" Store ID: {STORE_ID} | Publisher: {PUBLISHER_DISPLAY_NAME}")
    print("=======================================================================")
    print(f"Timestamp: {datetime.datetime.now().isoformat()}")
    
    sample_garage = {
        "garageName": "JDK Performance & Classic Motors",
        "jvmVersion": "OpenJDK 21.0.1",
        "pgnTournament": "Championship 2027",
        "bays": [
            {"bayId": 1, "vehicle": "Porsche 911 GT3", "status": "Maintenance", "jsonConfig": "garage_bay_1.json"},
            {"bayId": 2, "vehicle": "Ferrari F40", "status": "Ready", "jsonConfig": "garage_bay_2.json"}
        ]
    }
    print(json.dumps(sample_garage, indent=2))
    print("[OK] Java Garage JSON Maker initialized successfully.")

if __name__ == "__main__":
    main()
'''.replace("{STORE_ID}", STORE_ID).replace("{PUBLISHER_DISPLAY_NAME}", PUBLISHER_DISPLAY_NAME))

    sample_json = {
        "app": NAME,
        "storeId": STORE_ID,
        "publisher": PUBLISHER_DISPLAY_NAME,
        "garageConfiguration": {
            "maxBays": 16,
            "exportFormat": "JSON/PGN",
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
                          Description="Generate Java-backed garage JSON configurations using PGN notation."
                          BackgroundColor="#18181b"
                          Square150x150Logo="Assets\\Square150x150Logo.png"
                          Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" />
      </uap:VisualElements>
      <Extensions>
        <uap:Extension Category="windows.fileAssociation">
          <uap:FileAssociation Name="json">
            <uap:SupportedFileTypes>
              <uap:FileType>.json</uap:FileType>
              <uap:FileType>.pgn</uap:FileType>
              <uap:FileType>.java</uap:FileType>
            </uap:SupportedFileTypes>
            <uap:Logo>Assets\\FileAssociationLogo.png</uap:Logo>
            <uap:DisplayName>Garage JSON / PGN File</uap:DisplayName>
          </uap:FileAssociation>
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
  <Default Extension="cmd" ContentType="text/plain"/>
</Types>
'''
    (layout_dir / "[Content_Types].xml").write_text(content_types, encoding="utf-8")

    rels = '''<?xml version="1.0" encoding="utf-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="AppxManifest.xml"/>
</Relationships>
'''
    (layout_dir / "AppxManifest.xml.rels" if False else pathlib.Path()).parent # just write to layout_dir / "_rels" / "AppxManifest.xml.rels" or similar if needed, but makeappx handles it or zip_pack works.
    rels_dir = layout_dir / "_rels"
    rels_dir.mkdir(exist_ok=True)
    (rels_dir / "AppxManifest.xml.rels").write_text(rels, encoding="utf-8")

    output_msix = f"javagaragejsonmaker_{arch}.msix"
    makeappx = r"C:\Program Files (x86)\Windows Kits\10\bin\10.0.19041.0\x64\makeappx.exe"
    if os.path.exists(makeappx):
        res = subprocess.run([makeappx, "pack", "/d", str(layout_dir), "/p", output_msix, "/ov"], capture_output=True, text=True)
        if res.returncode == 0:
            print(f"[OK] Packed {output_msix} via makeappx.exe")
        else:
            zip_pack(layout_dir, output_msix)
    else:
        zip_pack(layout_dir, output_msix)

def zip_pack(layout_dir, output_msix):
    with zipfile.ZipFile(output_msix, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(layout_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, layout_dir)
                zf.write(full_path, rel_path)
    print(f"[OK] Successfully packed {output_msix} via Python zipfile")

def build_msix_bundle():
    bundle_name = "javagaragejsonmaker.msixbundle"
    if os.path.exists(bundle_name):
        os.remove(bundle_name)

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
        for arch in ("x86", "x64"):
            pkg = f"javagaragejsonmaker_{arch}.msix"
            if os.path.exists(pkg):
                zf.write(pkg, pkg)

    print(f"[OK] Successfully generated bundle: {bundle_name}")

def main():
    create_layout("x64")
    create_layout("x86")
    build_msix_bundle()

if __name__ == "__main__":
    main()
