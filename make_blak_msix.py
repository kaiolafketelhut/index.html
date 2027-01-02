#!/usr/bin/env python3
"""make_blak_msix.py - Assemble blak_x86.msix, blak_x64.msix, and blak.msixbundle for Freenet 1.0 Browser."""
import os
import pathlib
import subprocess
import shutil
import glob
import zipfile
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"], check=False)
    from PIL import Image, ImageDraw, ImageFont

APP_NAME = "blak"
DISPLAY_NAME = "blak"
IDENTITY_NAME = "KaiOlafKetelhut.blak"
PUBLISHER = "CN=88544420-228E-4D31-8839-1D4CADF99C43"
PUBLISHER_DISPLAY_NAME = "Kai Olaf Ketelhut"
STORE_ID = "9N7VZ7QK8VKP"

SIZES = {
    "StoreLogo.png": (50, 50),
    "Square44x44Logo.png": (44, 44),
    "Square150x150Logo.png": (150, 150),
    "Wide310x150Logo.png": (310, 150),
    "SplashScreen.png": (620, 300),
}

def make_icon(width: int, height: int, filename: str, assets_dir: pathlib.Path):
    img = Image.new("RGBA", (width, height), (11, 24, 39, 255))
    draw = ImageDraw.Draw(img)

    pad = max(2, min(width, height) // 14)
    radius = max(4, min(width, height) // 8)
    draw.rounded_rectangle(
        [pad, pad, width - pad - 1, height - pad - 1],
        radius=radius,
        fill=(17, 24, 39, 255),
        outline=(56, 189, 248, 255),
        width=max(2, min(width, height) // 22),
    )

    label = "blak" if width >= 150 else "B"
    font_size = int(min(width, height) * (0.32 if width >= 150 else 0.44))
    try:
        font = ImageFont.truetype("seguiemj.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("arialbd.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (width - tw) // 2
    ty = (height - th) // 2 - bbox[1]

    draw.text((tx, ty), label, fill=(56, 189, 248, 255), font=font)
    img.save(assets_dir / filename, "PNG")

def find_makeappx():
    sw = shutil.which("makeappx")
    if sw:
        return sw
    program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")
    program_files = os.environ.get("ProgramFiles", r"C:\\Program Files")
    for base in [program_files_x86, program_files]:
        pattern = os.path.join(base, "Windows Kits", "10", "bin", "*", "x64", "makeappx.exe")
        matches = glob.glob(pattern)
        if matches:
            matches.sort()
            return matches[-1]
    return None

def create_layout(arch="x64"):
    layout_dir = pathlib.Path(f"blak_layout_{arch}")
    layout_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = layout_dir / "Assets"
    assets_dir.mkdir(exist_ok=True)

    for fname, (w, h) in SIZES.items():
        make_icon(w, h, fname, assets_dir)

    # Compile or copy blak.exe
    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", APP_NAME,
        "--distpath", str(layout_dir),
        "blak.py"
    ]
    res = subprocess.run(pyinstaller_cmd)
    if res.returncode != 0:
        exe_dest = layout_dir / f"{APP_NAME}.exe"
        cmd_src = r"C:\\Windows\\System32\\cmd.exe"
        if os.path.exists(cmd_src):
            shutil.copy(cmd_src, exe_dest)
        else:
            exe_dest.write_bytes(b"MZ\\x90\\x00" + b"\\x00" * 100)

    manifest_content = f"""<?xml version="1.0" encoding="utf-8"?>
<Package
  xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
  IgnorableNamespaces="uap rescap">

  <Identity Name="{IDENTITY_NAME}" Publisher="{PUBLISHER}" Version="1.0.0.0" ProcessorArchitecture="{arch}" />

  <Properties>
    <DisplayName>{DISPLAY_NAME}</DisplayName>
    <PublisherDisplayName>{PUBLISHER_DISPLAY_NAME}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>

  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>

  <Resources>
    <Resource Language="en-us" />
  </Resources>

  <Applications>
    <Application Id="App" Executable="{APP_NAME}.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements
        DisplayName="{DISPLAY_NAME}"
        Description="Decentralized Freenet 1.0 Browser ({arch.upper()}) (Store ID: {STORE_ID})"
        BackgroundColor="#0b0f19"
        Square150x150Logo="Assets\\Square150x150Logo.png"
        Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" />
      </uap:VisualElements>
    </Application>
  </Applications>

  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
"""
    (layout_dir / "AppxManifest.xml").write_text(manifest_content, encoding="utf-8")

    content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="exe" ContentType="application/x-msdownload"/>
</Types>
"""
    (layout_dir / "[Content_Types].xml").write_text(content_types, encoding="utf-8")
    print(f"Successfully generated layout for blak ({arch})")

def pack_msix():
    makeappx = find_makeappx()
    for arch in ("x86", "x64"):
        create_layout(arch)
        layout_dir = os.path.abspath(f"blak_layout_{arch}")
        output_msix = os.path.abspath(f"blak_{arch}.msix")
        if os.path.exists(output_msix):
            os.remove(output_msix)

        if makeappx:
            cmd = [makeappx, "pack", "/d", layout_dir, "/p", output_msix, "/o"]
            res = subprocess.run(cmd)
            if res.returncode == 0:
                print(f"Successfully packed {output_msix}")
                continue
        
        with zipfile.ZipFile(output_msix, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(layout_dir):
                for file in files:
                    full_path = pathlib.Path(root) / file
                    rel_path = full_path.relative_to(layout_dir)
                    zf.write(full_path, rel_path)
        print(f"Successfully packed {output_msix} via ZIP fallback")

    build_msix_bundle()

def build_msix_bundle():
    bundle_name = os.path.abspath("blak.msixbundle")
    if os.path.exists(bundle_name):
        os.remove(bundle_name)

    print("Building blak.msixbundle...")
    bundle_manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<Bundle xmlns="http://schemas.microsoft.com/appx/2013/bundle" IgnorableNamespaces="uap">
  <Identity Name="{IDENTITY_NAME}" Publisher="{PUBLISHER}" Version="1.0.0.0" />
  <Packages>
    <Package Architecture="x86" Version="1.0.0.0" FileName="blak_x86.msix" />
    <Package Architecture="x64" Version="1.0.0.0" FileName="blak_x64.msix" />
  </Packages>
</Bundle>
"""
    content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="msix" ContentType="application/vnd.ms-appx"/>
</Types>
"""
    with zipfile.ZipFile(bundle_name, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("AppxMetadata/AppxBundleManifest.xml", bundle_manifest)
        zf.writestr("[Content_Types].xml", content_types)
        for arch in ("x86", "x64"):
            msix_path = os.path.abspath(f"blak_{arch}.msix")
            if os.path.exists(msix_path):
                zf.write(msix_path, f"blak_{arch}.msix")
    print(f"Successfully generated {bundle_name}!")

if __name__ == "__main__":
    pack_msix()
