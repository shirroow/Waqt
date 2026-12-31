import os,sys,subprocess,json,re,tempfile,hashlib,zipfile,shutil
from pathlib import Path
from urllib.request import urlopen,Request
version='1.1.0'
base='https://api.github.com/repos/shirroow/Waqt'
store=Path(os.environ['LOCALAPPDATA'])/'Waqt'/'versions'
def number(v):
    if not re.fullmatch(r'\d{1,5}\.\d{1,5}\.\d{1,5}',v):raise ValueError('Version')
    return tuple(map(int,v.split('.')))
def redirect():
    if not getattr(sys,'frozen',False) or '--test' in sys.argv:return
    try:
        v=(store/'active.txt').read_text().strip()
        if number(v)>number(version):
            exe=store/v/'Waqt'/'Waqt.exe'
            if exe.is_file():
                subprocess.Popen([str(exe)]+sys.argv[1:],cwd=exe.parent)
                sys.exit()
    except (OSError,ValueError):pass
def get(url):
    return urlopen(Request(url,headers={'User-Agent':'Waqt/'+version,'Accept':'application/vnd.github+json'}),timeout=25)
def stage(file,v,digest):
    if number(v)<=number(version):raise ValueError('Old version')
    with open(file,'rb') as f:
        if 'sha256:'+hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('Digest mismatch')
    with zipfile.ZipFile(file) as z:
        if sum(i.file_size for i in z.infolist())>600000000:raise ValueError()
        for i in z.infolist():
            if not i.filename.startswith('Waqt/') or any(x in i.filename for x in ('..',':','\\')):raise ValueError('Invalid path')
        if 'Waqt/Waqt.exe' not in z.namelist():raise ValueError()
        with tempfile.TemporaryDirectory(dir=store) as tmp:
            z.extractall(tmp)
            Path(tmp).rename(store/v)
    pending=store/'active.new'
    pending.write_text(v);pending.replace(store/'active.txt')
def check():
    from urllib.error import HTTPError
    with get(base) as r:
        if json.load(r)['id']!=1319036006:raise ValueError()
    try:
        with get(base+'/releases/latest') as r:j=json.load(r)
    except HTTPError as e:
        if e.code==404:return 'No published releases yet'
        raise
    v=j['tag_name'].removeprefix('v')
    if number(v)<=number(version):return 'Up to date'
    asset=next(x for x in j['assets'] if x['name']=='Waqt-Windows.zip')
    url='https://github.com/shirroow/Waqt/releases/download/'+j['tag_name']+'/Waqt-Windows.zip'
    if asset['browser_download_url']!=url or not asset.get('digest'):raise ValueError()
    store.mkdir(parents=True,exist_ok=True)
    if (store/v).exists():return 'Update ready • quit and reopen Waqt'
    with tempfile.TemporaryDirectory(dir=store) as tmp:
        f=Path(tmp)/'release.zip'
        with get(url) as r,f.open('wb') as out:
            while chunk:=r.read(1024*1024):
                out.write(chunk)
                if out.tell()>180000000:raise ValueError()
        stage(f,v,asset['digest'])
    return 'Update ready • quit and reopen Waqt'

