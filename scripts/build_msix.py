import argparse
import os
import re
import shutil
import subprocess
import sys

# Default publisher details (placeholders)
DEFAULT_IDENTITY = "Grouvya.BillTracker"
DEFAULT_PUBLISHER = "CN=BE024639-01CB-457F-9A1F-38111A283733"
DEFAULT_PUBLISHER_NAME = "Grouvya!"


def find_makeappx():
    """Searches for makeappx.exe in standard Windows SDK installation paths."""
    search_paths = [
        r"C:\Program Files (x86)\Windows Kits\10\bin",
        r"C:\Program Files\Windows Kits\10\bin",
        r"C:\Program Files (x86)\Windows Kits\10\App Certification Kit",
    ]
    for base in search_paths:
        if os.path.exists(base):
            for root, _, files in os.walk(base):
                if "makeappx.exe" in files:
                    # Prefer x64 compiler if available
                    path = os.path.join(root, "makeappx.exe")
                    if "x64" in root:
                        return path
                    # Fallback to whatever is found first
                    fallback = path
            if "fallback" in locals():
                return fallback
    return None


def get_app_version(project_root):
    """Extracts __version__ from Billtracker_qt.py and converts it to a 4-part MS version."""
    py_file = os.path.join(project_root, "Billtracker_qt.py")
    if not os.path.exists(py_file):
        print(f"Error: '{py_file}' not found.")
        return "1.0.0.0"

    print("Extracting version from Billtracker_qt.py...")
    with open(py_file, "r", encoding="utf-8") as f:
        content = f.read()

    match = re.search(r"__version__\s*=\s*['\"]([^'\"]+)['\"]", content)
    if not match:
        print("Warning: __version__ variable not found in Billtracker_qt.py. Defaulting to 1.0.0.0.")
        return "1.0.0.0"

    raw_version = match.group(1)
    parts = raw_version.split(".")
    while len(parts) < 4:
        parts.append("0")
    formatted_version = ".".join(parts[:4])
    print(f"  Found version: {raw_version} -> Formatted for Windows: {formatted_version}")
    return formatted_version


def compile_pyinstaller(project_root):
    """Compiles the application in directory (--onedir) mode using PyInstaller."""
    print("Compiling application with PyInstaller (directory mode)...")

    # Prefer a working virtual environment, then the installed system interpreter.
    venv_python = os.path.join(project_root, ".venv", "Scripts", "python.exe")
    if os.path.exists(venv_python):
        try:
            subprocess.run([venv_python, "--version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            python_cmd = venv_python
        except (OSError, subprocess.CalledProcessError):
            python_cmd = sys.executable
    else:
        python_cmd = sys.executable

    # Command parameters targeting onedir compilation
    cmd = [
        python_cmd,
        "-m",
        "PyInstaller",
        "--onedir",
        "--windowed",
        "--noupx",
        "-y",
        "--add-data", "billtracker.ico;.",
        "--add-data", "billtracker.png;.",
        "--add-data", "tray.ico;.",
        "--add-data", "README.md;.",
        "--add-data", "README_GE.md;.",
        "--add-data", "icons;icons",
        "--icon", "billtracker.ico",
        "--name", "Billtracker_qt",
        "Billtracker_qt.py"
    ]

    print(f"Running command: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=project_root)
    if result.returncode != 0:
        print("Error: PyInstaller compilation failed.")
        sys.exit(1)

    dist_dir = os.path.join(project_root, "dist", "Billtracker_qt")
    if not os.path.exists(dist_dir):
        print(f"Error: Compiled distribution directory not found at {dist_dir}")
        sys.exit(1)

    print("PyInstaller compilation successful.")
    return dist_dir


def main():
    parser = argparse.ArgumentParser(description="Package BillTracker into an MSIX package.")
    parser.add_argument("--identity", default=DEFAULT_IDENTITY, help="Reserved Package Identity Name")
    parser.add_argument("--publisher", default=DEFAULT_PUBLISHER, help="Publisher Certificate Subject (CN=...)")
    parser.add_argument("--publisher-name", default=DEFAULT_PUBLISHER_NAME, help="Publisher Display Name")
    parser.add_argument("--skip-build", action="store_true", help="Skip PyInstaller build and package current dist")
    args = parser.parse_args()

    # Resolve paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    msix_stage = os.path.join(project_root, "msix_stage")

    print("=" * 60)
    print("           BillTracker MSIX Packaging Automation Script")
    print("=" * 60)

    # 1. Compile with PyInstaller
    if not args.skip_build:
        dist_dir = compile_pyinstaller(project_root)
    else:
        dist_dir = os.path.join(project_root, "dist", "Billtracker_qt")
        if not os.path.exists(dist_dir):
            print(f"Error: Dist directory '{dist_dir}' not found. Cannot skip build.")
            sys.exit(1)
        print("Skipping PyInstaller compilation. Using existing build.")

    # 2. Re-create MSIX staging directory
    if os.path.exists(msix_stage):
        print(f"Cleaning existing staging directory: {msix_stage}")
        shutil.rmtree(msix_stage)
    
    print(f"Creating MSIX staging directory: {msix_stage}")
    shutil.copytree(dist_dir, msix_stage)

    # 3. Generate Visual Assets
    print("Generating Store Visual Assets...")
    assets_script = os.path.join(script_dir, "build_store_assets.py")
    
    subprocess.run([sys.executable, assets_script], cwd=project_root, check=True)

    # Copy assets to the msix_stage folder
    src_assets = os.path.join(project_root, "Assets")
    dest_assets = os.path.join(msix_stage, "Assets")
    if os.path.exists(src_assets):
        shutil.copytree(src_assets, dest_assets)
        print("Copied Assets folder to MSIX staging.")
    else:
        print("Error: Visual assets not found. AppxManifest will reference missing files.")

    # 4. Generate AppxManifest.xml
    version = get_app_version(project_root)
    manifest_template = os.path.join(project_root, "AppxManifest.xml.template")
    manifest_output = os.path.join(msix_stage, "AppxManifest.xml")

    if not os.path.exists(manifest_template):
        print(f"Error: Manifest template not found at {manifest_template}")
        sys.exit(1)

    print("Generating AppxManifest.xml from template...")
    with open(manifest_template, "r", encoding="utf-8") as f:
        template_content = f.read()

    # Replace placeholders
    manifest_content = template_content.replace("{PACKAGE_IDENTITY_NAME}", args.identity)
    manifest_content = manifest_content.replace("{PUBLISHER_IDENTITY}", args.publisher)
    manifest_content = manifest_content.replace("{PUBLISHER_DISPLAY_NAME}", args.publisher_name)
    manifest_content = manifest_content.replace("{VERSION}", version)

    with open(manifest_output, "w", encoding="utf-8") as f:
        f.write(manifest_content)
    print(f"  AppxManifest.xml generated successfully at {manifest_output}")

    # 5. Pack staging directory using makeappx.exe
    makeappx_path = find_makeappx()
    if makeappx_path:
        print(f"Found Windows SDK compiler: {makeappx_path}")
        output_msix = os.path.join(project_root, "BillTracker.msix")
        
        # Remove old msix if exists
        if os.path.exists(output_msix):
            os.remove(output_msix)
            
        print("Compiling MSIX package...")
        pack_cmd = [makeappx_path, "pack", "/d", msix_stage, "/p", output_msix, "/o"]
        print(f"Running command: {' '.join(pack_cmd)}")
        result = subprocess.run(pack_cmd)
        
        if result.returncode == 0:
            print("\n" + "#" * 60)
            print("SUCCESS: MSIX Package compiled successfully!")
            print(f"Package location: {output_msix}")
            print("#" * 60)
            print("\nNote: To sideload/install this locally for testing, you must sign it.")
            print("However, you can upload this directly to the Microsoft Store as-is.")
        else:
            print("Error: makeappx compilation failed.")
    else:
        print("\n" + "=" * 60)
        print("WARNING: makeappx.exe (Windows SDK) was not found on your system.")
        print("Staging directory prepared successfully.")
        print("=" * 60)
        print("\nYou can package this staging folder using the MSIX Packaging Tool:")
        print("1. Open the 'MSIX Packaging Tool' (available on the Microsoft Store).")
        print("2. Click 'Package editor'.")
        print("3. Browse and open the AppxManifest.xml located at:")
        print(f"   {manifest_output}")
        print("4. Follow the prompt to package and sign/save your MSIX.")
        print("-" * 60)
        print("Alternatively, install the Windows SDK and re-run this script to automatically compile.")


if __name__ == "__main__":
    main()
