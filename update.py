import os, json, hashlib, plistlib, zipfile, tempfile, urllib.request, re
from pathlib import Path
from datetime import datetime, timezone
URL='https://cdn.stealthsurf.net/app/ios/latest/StealthSurf.ipa'
site=Path('site'); site.mkdir(exist_ok=True)
base=os.environ['SITE_URL'].rstrip('/')+'/'
with tempfile.TemporaryDirectory() as tmp:
    ipa=Path(tmp)/'app.ipa'; h=hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent':'StealthSurf-Source/1.0'}),timeout=120) as r, ipa.open('wb') as f:
        while chunk:=r.read(1024*1024):
            h.update(chunk); f.write(chunk)
    with zipfile.ZipFile(ipa) as z:
        paths=[p for p in z.namelist() if re.fullmatch(r'Payload/[^/]+\.app/Info\.plist',p)]
        if len(paths)!=1: raise ValueError('Expected one main app Info.plist')
        info=plistlib.loads(z.read(paths[0])); prefix=paths[0].removesuffix('Info.plist')
        icons=info.get('CFBundleIcons',{}).get('CFBundlePrimaryIcon',{}).get('CFBundleIconFiles',[])
        candidates=[p for p in z.namelist() if p.startswith(prefix) and '/' not in p[len(prefix):] and p.lower().endswith('.png') and any(p[len(prefix):].startswith(i.removesuffix('.png')) for i in icons)]
        if candidates:
            data=z.read(max(candidates,key=lambda p:z.getinfo(p).file_size))
            if data.startswith(b'\x89PNG\r\n\x1a\n') and b'CgBI' not in data[:40]: (site/'icon.png').write_bytes(data)
    digest=h.hexdigest(); version=info['CFBundleShortVersionString']; build=info['CFBundleVersion']; bundle=info['CFBundleIdentifier']
    old={}
    try: old=json.loads((site/'source.json').read_text())
    except (OSError,ValueError): pass
    if old.get('apps') and old['apps'][0]['versions'][0].get('sha256')==digest and old.get('sourceURL')==base+'source.json': print('Unchanged'); exit()
    date=datetime.now(timezone.utc).isoformat(timespec='seconds'); icon=base+('icon.png' if (site/'icon.png').exists() else 'fallback.png')
    release={'version':version,'buildVersion':build,'date':date,'size':ipa.stat().st_size,'downloadURL':URL,'sha256':digest}
    app={'name':'StealthSurf','bundleIdentifier':bundle,'developerName':'StealthSurf','localizedDescription':'Latest IPA from the StealthSurf CDN. Unofficial source.','iconURL':icon,'versions':[release], 'version':version,'versionDate':date,'downloadURL':URL,'size':ipa.stat().st_size,'appPermissions':{}}
    source={'name':'StealthSurf (unofficial)','identifier':'stealthsurf.unofficial.source','sourceURL':base+'source.json','iconURL':icon,'apps':[app],'news':[]}
    (site/'source.json').write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n')
    print(version,build,digest)
