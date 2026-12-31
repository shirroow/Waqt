import subprocess as sp,pathlib,os,secrets,zipfile,shutil,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path('res/raw').mkdir(parents=True,exist_ok=True)
for f in ('AmiriQuran.ttf','Amiri-LICENSE.txt','Readme.txt','cities.json','quran.json'):
    shutil.copyfile(Path('../source')/f,Path('assets')/f)
shutil.copyfile('../source/adhan.wav','res/raw/adhan.wav')
tools=Path('tools')
java=next(tools.rglob('java.exe'))
def run(*args):sp.run(list(map(str,args)),check=True)
ecj=(java,'-jar','tools/ecj.jar','-proc:none','-nowarn','-encoding','UTF-8')
out=Path('build')
out.mkdir(exist_ok=True)
aapt=tools/'aapt2.exe'
run(aapt,'compile','--dir','res','-o','build/resources.zip')
run(aapt,'link','-I','tools/android.jar','--manifest','AndroidManifest.xml','--java','build/generated','-A','assets','-0','wav','-o','build/base.apk','build/resources.zip')
run(*ecj,'-source','8','-target','8','-classpath','tools/android.jar','-d','build/classes',*Path('src').glob('*.java'),*Path('build/generated').rglob('*.java'))
if '--compile' in sys.argv:sys.exit(0)
run(java,'-cp','tools/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib','tools/android.jar','--output','build',*Path('build/classes').rglob('*.class'))
shutil.copyfile('build/base.apk','build/unsigned.apk')
with zipfile.ZipFile('build/unsigned.apk','a') as z:z.write('build/classes.dex','classes.dex',compress_type=zipfile.ZIP_DEFLATED)
run(*ecj,'-17','-classpath','tools/apksig.jar','-d','build','Sign.java')
Path('private').mkdir(exist_ok=True)
pw=Path('private/password')
if not pw.exists():pw.write_text(secrets.token_hex(32))
os.environ['WAQT_STORE']=pw.read_text().strip()
if not Path('private/signing.p12').exists():
    run(java.with_name('keytool.exe'),'-genkeypair','-alias','waqt','-keystore','private/signing.p12','-storetype','PKCS12','-storepass:env','WAQT_STORE','-keyalg','RSA','-keysize','3072','-validity','10000','-dname','CN=Waqt Android, O=shirroow')
target=Path('../outputs/Waqt-Android.apk')
target.parent.mkdir(exist_ok=True)
run(java,'-cp','build;tools/apksig.jar','Sign',target)
run(aapt,'dump','badging',target)


