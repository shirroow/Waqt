import updates as u, tempfile, hashlib, json,io
from pathlib import Path
from unittest.mock import patch
with tempfile.TemporaryDirectory() as tmp:
    u.store=Path(tmp)
    data=b'inert setup fixture'
    url='https://github.com/shirroow/Waqt/releases/download/v2.3.0/Waqt-Setup.exe'
    asset={'name':'Waqt-Setup.exe','browser_download_url':url,'digest':'sha256:'+hashlib.sha256(data).hexdigest()}
    def mock(link):
        if link==url:return io.BytesIO(data)
        if link==u.base:return io.BytesIO(b'{"id":1319036006}')
        return io.BytesIO(json.dumps(dict(tag_name='v2.3.0',assets=[asset])).encode())
    with patch.object(u,'get',mock),patch.object(u.subprocess,'Popen') as launch:
        assert u.check().startswith('Update ready')
        assert u.install() and launch.call_count==1
        u.pending[0].write_bytes(b'broken')
        assert not u.install()
        assert u.check().startswith('Update ready')
        asset['digest']='sha256:invalid'
        try:u.check()
        except ValueError:pass
        else:raise AssertionError()
        assert not u.install()
print('Download, verification, restart dispatch and tamper rejection passed')


