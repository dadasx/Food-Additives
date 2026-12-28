"""Check both debug and release packages before copying to dist/."""
import argparse,hashlib,json,struct,subprocess,xml.etree.ElementTree as ET,zipfile
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('apk',type=Path)
parser.add_argument('--unsigned',action='store_true')
args=parser.parse_args()
path=args.apk

def run(*command):
    return subprocess.check_output([*command,str(path)],text=True)

def require(condition,message):
    if not condition:
        raise ValueError(message)

print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
if not args.unsigned:
    print(run('apksigner','verify','--verbose','--print-certs'))
else:
    print('Unsigned release build. Not installable.')
print(run('aapt','dump','badging').split('application-label:')[0][:1300])
run('zipalign','-c','-P','16','4')
root=ET.fromstring(run('apkanalyzer','manifest','print'))
a='{http://schemas.android.com/apk/res/android}'
require(root.get('package')=='com.foodadditiveguide.app','package')
require(root.get(a+'versionCode')=='10001' and root.get(a+'versionName')=='1.0.0-preview.2','version')
sdk=root.find('uses-sdk')
require(sdk.get(a+'minSdkVersion')=='26' and sdk.get(a+'targetSdkVersion')=='36','SDK')
perms={x.get(a+'name') for x in root if x.tag.startswith('uses-permission')}
print('permissions',sorted(perms))
require(not any(p.startswith('android.permission.') for p in perms),'platform permissions')
app=root.find('application')
require(app.get(a+'allowBackup')=='false' and app.get(a+'usesCleartextTraffic')=='false','privacy')
exported=[e.get(a+'name') for e in app if e.get(a+'exported')=='true']
print('exported',exported)
require(exported==['com.foodadditiveguide.app.MainActivity'],'extra exported components')
with zipfile.ZipFile(path) as apk:
    require(apk.testzip() is None,'CRC')
    require(not any(n.lower().endswith(('.jks','.keystore','.key','.pem','.p12')) or 'fixture' in n.lower()
                    for n in apk.namelist()),'fixture or key')
    asset=apk.read('assets/catalog/catalog.db')
    info=json.loads(apk.read('assets/catalog/manifest.json'))
    require(info['sha256']==hashlib.sha256(asset).hexdigest(),'asset hash')
    debug=app.get(a+'debuggable')=='true'
    expected=Path('app/src/debug/assets/catalog' if debug and Path('app/src/debug/assets/catalog/catalog.db').exists()
                  else 'app/src/main/assets/catalog')
    require(asset==(expected/'catalog.db').read_bytes() and info==json.loads((expected/'manifest.json').read_text()),
            'wrong catalog')
    if not debug:
        require('preview' not in info and b'upload_names' not in asset,'debug preview in release')
    elif 'preview' in info:
        require(info['preview']=='upload_names' and 'DEBUG_PREVIEW_ONLY' in info['blockers'],'preview disclosure')
    print('DB',len(asset),info['sha256'],info['content_version'],info['blockers'])
    for n in apk.namelist():
        if n.startswith(('lib/arm64-v8a/','lib/x86_64/')) and n.endswith('.so'):
            b=apk.read(n)
            off=struct.unpack_from('<Q',b,32)[0]
            size,count=struct.unpack_from('<HH',b,54)
            aligns=[struct.unpack_from('<Q',b,p+48)[0] for p in range(off,off+size*count,size)
                    if struct.unpack_from('<I',b,p)[0]==1]
            require(min(aligns)>=16384,n)
            print(n,'LOAD align',aligns)
print('Package checks passed. Catalog release eligibility is a separate gate.')
