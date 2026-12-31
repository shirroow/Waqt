import concurrent.futures,urllib.request,zipfile,pathlib,shutil
urls={'platform.zip':'https://dl.google.com/android/repository/platform-35_r02.zip','aapt.jar':'https://dl.google.com/dl/android/maven2/com/android/tools/build/aapt2/8.7.3-12006047/aapt2-8.7.3-12006047-windows.jar','r8.jar':'https://dl.google.com/dl/android/maven2/com/android/tools/r8/8.7.18/r8-8.7.18.jar','apksig.jar':'https://dl.google.com/dl/android/maven2/com/android/tools/build/apksig/8.7.3/apksig-8.7.3.jar','ecj.jar':'https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.38.0/ecj-3.38.0.jar'}
def get(pair):
    file,url=pair
    try:
        if not zipfile.is_zipfile(file):
            with urllib.request.urlopen(url,timeout=90) as r,open(file,'wb') as out:shutil.copyfileobj(r,out)
        with zipfile.ZipFile(file) as z:
            if z.testzip():raise ValueError('bad zip')
            for n in z.namelist():
                if n.split('/')[-1] in ('android.jar','aapt2.exe'):pathlib.Path(n.split('/')[-1]).write_bytes(z.read(n))
        print(file,pathlib.Path(file).stat().st_size,flush=True)
    except Exception as e:print(file,e,flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(get,urls.items()))

