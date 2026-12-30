"""Render the catalog's Compose tree on a dedicated, already configured Android test AVD."""
from pathlib import Path
from datetime import datetime, timezone
import os
import struct
import subprocess
import sys

root = Path(__file__).resolve().parents[4]
serial = os.getenv('ANDROID_SERIAL', '')
if not serial.startswith('emulator-'):
    sys.exit('Select a dedicated test emulator with ANDROID_SERIAL')


def adb(*args):
    return subprocess.check_output(['adb', '-s', serial, *args], timeout=600)


target = root/'dist/visual'/datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
target.mkdir(parents=True)
started = int(adb('shell', 'date', '+%s'))
log = adb('shell', 'am', 'instrument', '-w', '-r', '-e', 'guideScreens', 'true',
          '-e', 'class', 'com.foodadditiveguide.app.GuideVisualTest',
          'com.foodadditiveguide.app.test/androidx.test.runner.AndroidJUnitRunner')
(target/'runner.txt').write_bytes(log)
if b'OK (1 test)' not in log:
    sys.exit(f'Visual test failed. Read {target}/runner.txt')
for name, width, height in [
    ('narrow', 320, 533), ('phone', 390, 820), ('detail', 390, 820),
    ('codes', 390, 820), ('law', 390, 820), ('evidence', 390, 820), ('assessment', 390, 820),
    ('large-text', 390, 820), ('wide', 920, 820), ('categories', 920, 820), ('settings', 920, 820)
]:
    path = 'cache/guide-'+name+'.png'
    # Smaller emulators may skip the wide portion and retain cached files from an earlier run.
    modified = int(adb('shell', 'run-as', 'com.foodadditiveguide.app', 'stat', '-c', '%Y', path))
    if modified < started:
        sys.exit(f'{name}: stale capture. Check the available viewport and rerun.')
    data = adb('exec-out', 'run-as', 'com.foodadditiveguide.app', 'cat', path)
    if (data[:8] != b'\x89PNG\r\n\x1a\n' or data[-8:-4] != b'IEND' or
            struct.unpack('>II', data[16:24]) != (width, height)):
        sys.exit(f'{name}: incomplete capture. Use a test viewport with at least 920 x 820 available pixels')
    (target/(name+'.png')).write_bytes(data)
print(f'Open each image for review in {target}')
