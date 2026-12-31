import updates as u, tempfile, zipfile, hashlib, wave
from pathlib import Path
from unittest.mock import patch
with tempfile.TemporaryDirectory() as tmp:
    u.store=Path(tmp)
    f=Path(tmp)/'asset.zip'
    with zipfile.ZipFile(f,'w') as z:z.writestr('Waqt/Waqt.exe',b'inert fixture')
    try:u.stage(f,'1.2.0','sha256:invalid')
    except ValueError:pass
    else:raise AssertionError()
    assert not (u.store/'active.txt').exists()
    u.stage(f,'1.2.0','sha256:'+hashlib.sha256(f.read_bytes()).hexdigest())
    assert (u.store/'active.txt').read_text()=='1.2.0'
    with patch.object(u.sys,'frozen',True,create=True),patch.object(u.subprocess,'Popen') as start:
        try:u.redirect()
        except SystemExit:pass
        assert start.call_count==1
    with zipfile.ZipFile(f,'w') as z:z.writestr('Waqt/../escape',b'data')
    try:u.stage(f,'1.3.0','sha256:'+hashlib.sha256(f.read_bytes()).hexdigest())
    except ValueError:pass
    else:raise AssertionError()
print('Digest, extraction, version dispatch, traversal rejection passed')
with wave.open('adhan.wav') as w:
    print('PCM duration',w.getnframes()/w.getframerate())
    assert w.getnframes()/w.getframerate()>150
import waqt as q
with patch.object(q.winsound,'PlaySound') as sound:
    class Dummy:custom=''
    q.Window.play(Dummy())
    assert sound.call_args.args[0].endswith('adhan.wav')
    q.Window.stop(Dummy())
    assert sound.call_args.args[0]==None
print('Playback and stop dispatch passed')

