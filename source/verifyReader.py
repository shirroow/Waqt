import sys,json,wave,tempfile
from pathlib import Path
from unittest.mock import patch
sys.argv+=['--test','--arabic']
import waqt as w,reader,language
app=w.QApplication(sys.argv);w.theme(app)
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp);language.file=tmp/'choice';language.test=False
    def choose():
        d=app.activeModalWidget()
        d.lang.setCurrentIndex(1);d.alert.setChecked(True);d.sound.setChecked(True);d.auto.setChecked(False);d.ok.click()
    w.QTimer.singleShot(100,choose);language.onboarding(tmp/'prefs',tmp/'config')
    assert json.loads((tmp/'prefs').read_text())[1] and json.loads((tmp/'config').read_text())==[True,'',False]
    language.onboarding(tmp/'prefs',tmp/'config')
    assert w.QApplication.layoutDirection()==w.Qt.RightToLeft
    lang=w.Window();lang.timer.stop();lang.listen()
    r=lang.reader
    assert r.chapters.count()==114 and sum(len(s[2]) for s in reader.book)==6236
    for i in range(114):
        r.chapters.setCurrentRow(i);assert reader.book[i][2][-1] in r.text.toPlainText()
    assert all(reader.verse(n) for n,_ in w.verses)
    r.close()
    lang.custom=str(tmp/'silent.wav')
    with wave.open(lang.custom,'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''));f.writeframes(bytes(160000))
    lang.sound=True
    with patch.object(w.winsound,'PlaySound',wraps=w.winsound.PlaySound) as play:
        lang.notify('Isha');app.processEvents()
        assert play.call_args.args[0]==lang.custom
        lang.notice.grab().save('Notice.png')
        lang.notice.button.click();assert lang.notice is None and play.call_args.args==(None,0)
    print('Onboarding, all 114 surahs, Arabic verses and Stop passed')

