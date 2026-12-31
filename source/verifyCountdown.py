import sys
sys.argv.append('--test')
import waqt as w
from unittest.mock import patch
from PySide6.QtTest import QTest
app=w.QApplication(sys.argv);w.theme(app);w.lang.apply()
win=w.Window();win.show();win.timer.stop();app.processEvents()
timer=win.countdown
for before,after,target in [(36000,35999,'09:59:59'),(3600,3599,'00:59:59'),(60,59,'00:00:59'),(1,0,'00:00:00')]:
    timer.showTime(before);timer.showTime(after);QTest.qWait(90)
    assert timer.units[2].anim.state()==w.QAbstractAnimation.Running
    QTest.qWait(190)
    assert ':'.join(u.value for u in timer.units)==target
class Fixed(w.datetime):
    @classmethod
    def now(cls,tz=None):return current
with patch.object(w,'datetime',Fixed):
    for i,x in enumerate(win.times[1]):
        current=x-w.timedelta(seconds=1);win.tick()
        assert timer.last==1
        current=x;win.tick()
        assert timer.last>60
        assert w.tr(w.names[(i+1)%5]) in win.next.text()
    assert ('غدًا' if w.lang.ar else 'Tomorrow') in win.next.text()
print('Four timer rollovers and five prayer changes passed')

