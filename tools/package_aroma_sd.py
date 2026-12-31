#!/usr/bin/env python3
"""Package the seven tested, redistributable Aroma WUMS modules for Cemu's SD card."""
import argparse
import hashlib
import zipfile
from pathlib import Path

MODULES = {
    "AromaBaseModule.wms": "AromaBaseModule",
    "ButtonComboModule.wms": "ButtonComboModule",
    "FunctionPatcherModule.wms": "FunctionPatcherModule",
    "KernelModule.wms": "KernelModule",
    "MemoryMappingModule.wms": "MemoryMappingModule",
    "NotificationModule.wms": "NotificationModule",
    "PluginBackend.wms": "WiiUPluginLoaderBackend",
}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("module_directory", type=Path)
parser.add_argument("output_zip", type=Path)
parser.add_argument("--license", type=Path, required=True, help="GPL-3.0 license text")
args = parser.parse_args()

files = {name: (args.module_directory / name).read_bytes() for name in MODULES}
for name, contents in files.items():
    if not contents.startswith(b"\x7fELF"):
        raise SystemExit(f"{name}: not a WUMS ELF image")
readme = """Cemu Aroma tested SD modules

Extract this archive into Cemu's user data directory. The WMS files must land in
sdcard/wiiu/environments/aroma/modules/. In Cemu, enable Aroma plugins under
Options > General settings > General. Put WPS plugin files in the neighboring
sdcard/wiiu/environments/aroma/plugins/ directory.

These are the seven modules tested with this emulator fork. They do not include
Wii Street U, its Revival plugin, console system files, or other games.
The Wii Street U Revival plugin and overlay are separate downloads.

Wii Street U also needs Nintendo system RPL files from your own Wii U dump.
The tested startup loaded snd_user.rpl, nsyskbd.rpl, swkbd.rpl, and
erreula.rpl from Cemu's cafeLibs directory. These are not Aroma modules and
are not included in this archive. The native keyboard and dialog RPLs
also need these paths in Cemu's MLC folder:
sys/title/0005001b/1004f000/content/00/swkbd/swkbd.pack
sys/title/0005001b/10051000/content/00/erreula/erreula.pack
Full setup guide: https://github.com/Clone-34242342/Cemu-Aroma/blob/python-debugging/docs/WII_STREET_U.md

Each module is GPL-3.0 licensed. Upstream source repositories:
"""
for name, repo in MODULES.items():
    readme += f"{name}: https://github.com/wiiu-env/{repo}\n"
readme += "\nSHA-256:\n"
for name, contents in files.items():
    readme += f"{hashlib.sha256(contents).hexdigest()}  {name}\n"
args.output_zip.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(args.output_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    archive.writestr("README.txt", readme)
    archive.writestr("GPL-3.0.txt", args.license.read_bytes())
    for name, contents in files.items():
        archive.writestr(f"sdcard/wiiu/environments/aroma/modules/{name}", contents)
print(args.output_zip)
