import sys,tempfile
from unittest.mock import patch
from pathlib import Path
sys.argv.append('--test')
import waqt as w
app=w.QApplication(sys.argv);w.theme(app);w.lang.apply()
with tempfile.TemporaryDirectory() as tmp:
    w.display=Path(tmp)/'display'
    w.prefs=Path(tmp)/'prefs';w.options=Path(tmp)/'options';w.lang.file=Path(tmp)/'lang'
    def create():
        win=w.Window();win.timer.stop();win.show();app.processEvents()
        return win
    def edit(win,accept=True):
        def choose():
            d=app.activeModalWidget()
            box=next(x for x in d.findChildren(w.QCheckBox) if 'Qibla' in x.text() or 'القبلة' in x.text())
            box.toggle()
            if accept:d.accept()
            else:d.reject()
        w.QTimer.singleShot(50,choose)
        with patch.object(w.winreg,'CreateKey',side_effect=PermissionError),patch.object(w.QMessageBox,'warning'):
            win.settings()
    win=create();assert win.qiblaRow.isHidden()
    edit(win,False);assert win.qiblaRow.isHidden()
    edit(win);assert not win.qiblaRow.isHidden()
    sys.argv.remove('--test')
    with patch.object(w.Window,'refresh'),patch.object(w.Window,'checkUpdates'):
        win2=create();assert not win2.qiblaRow.isHidden()
        edit(win2);assert win2.qiblaRow.isHidden() and create().qiblaRow.isHidden()
    print('Qibla default, cancel, enable, disable and restart checks passed')

