"""Capture this app only, on an explicitly selected test device."""
import os
from pathlib import Path
import re
import struct
import subprocess
import sys

if len(sys.argv) != 2 or not re.fullmatch('[a-z0-9_-]+', sys.argv[1]) or not os.getenv('ANDROID_SERIAL'):
    sys.exit('Set ANDROID_SERIAL and supply a lowercase screenshot name')
root = Path(__file__).resolve().parents[4]
folder = root/'dist/visual'
folder.mkdir(parents=True, exist_ok=True)
file = folder/(sys.argv[1]+'.png')


def adb(*args):
    return subprocess.check_output(['adb', '-s', os.environ['ANDROID_SERIAL'], *args], timeout=60)


def foreground():
    windows = adb('shell', 'dumpsys', 'window', 'windows')
    if not re.search(rb'mCurrentFocus=[^\n]* com\.foodadditiveguide\.app/', windows):
        sys.exit('Bring Food Additive Guide to the foreground and dismiss dialogs')


foreground()
png = adb('exec-out', 'screencap', '-p')
foreground()
if png[:8] != b'\x89PNG\r\n\x1a\n' or png[-8:-4] != b'IEND':
    sys.exit('Incomplete screenshot')
info = adb('shell', 'wm size; wm density; settings get system font_scale').decode()
with file.open('xb') as out:
    out.write(png)
file.with_suffix('.txt').write_text(info)
print(file, struct.unpack('>II', png[16:24]), info.strip())
