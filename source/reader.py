import json,unicodedata,sys
from pathlib import Path
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtMultimedia import QMediaPlayer,QAudioOutput
from night import dark,label
book=json.loads(Path(__file__).with_name('quran.json').read_text(encoding='utf8'))
base='https://cdn.mp3quran.net/audio/mishary-alafasy/r1/'
def verse(ref):
    a,b=map(int,ref.split(':'))
    text=book[a-1][2][b-1]
    if a!=1 and b==1:text=text.removeprefix(book[0][2][0]+' ')
    return text
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower().replace('ٱ','ا')) if c.isalnum())
def duration(n):
    m,s=divmod(max(0,n)//1000,60)
    return f'{m//60}:{m%60:02}:{s:02}' if m>=60 else f'{m}:{s:02}'
def btn(text,fn):
    b=QPushButton(text);b.clicked.connect(fn);b.setCursor(Qt.PointingHandCursor);return b
class Reader(QDialog):
    def __init__(self,owner,ar):
        super().__init__(owner);dark(self)
        self.owner=owner;self.t=t=lambda e,a:a if ar else e
        self.resize(790,590);self.setWindowTitle(t('Quran','القرآن الكريم'))
        self.player=QMediaPlayer(self);self.out=QAudioOutput(self);self.player.setAudioOutput(self.out)
        self.out.setVolume(.7)
        l=QVBoxLayout(self);l.setContentsMargins(22,18,22,18);l.setSpacing(12)
        l.addWidget(label(t('The Holy Quran','القرآن الكريم'),23,'black'))
        l.addWidget(label(t('Mishary Alafasy   ·   Hafs   ·   Audio via MP3Quran requires internet','مشاري العفاسي   ·   حفص عن عاصم   ·   التلاوة عبر MP3Quran تتطلب الإنترنت'),14,'#bcc3e1'))
        row=QHBoxLayout();l.addLayout(row,1);left=QVBoxLayout();row.addLayout(left)
        search=QLineEdit();search.setPlaceholderText(t('Surah name or number','اسم السورة أو رقمها'));left.addWidget(search)
        self.chapters=QListWidget();self.chapters.setFixedWidth(235);left.addWidget(self.chapters)
        for i,(a,e,_) in enumerate(book,1):
            self.chapters.addItem(str(i)+'   '+(a if ar else e))
        self.chapters.setStyleSheet('font:17px "Segoe UI";padding:2px')
        def find(q):
            q=norm(q.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')))
            for i,(a,e,_) in enumerate(book):
                self.chapters.item(i).setHidden(bool(q) and q!=str(i+1) and q not in norm(a) and q not in norm(e))
        search.textChanged.connect(find)
        col=QVBoxLayout();row.addLayout(col,1);self.title=label('',20);col.addWidget(self.title)
        self.text=QTextBrowser();self.text.setLayoutDirection(Qt.RightToLeft)
        self.text.setStyleSheet('background:#131726;border:0;border-radius:12px;padding:14px;color:#f7f1de;font:26px "Amiri Quran"')
        col.addWidget(self.text)
        self.status=label('',13,'#bec8f7');col.addWidget(self.status)
        self.slider=QSlider(Qt.Horizontal);self.slider.setLayoutDirection(Qt.LeftToRight);self.slider.setRange(0,0)
        self.slider.sliderMoved.connect(self.player.setPosition)
        seek=QHBoxLayout();seek.setDirection(QBoxLayout.LeftToRight)
        self.elapsed=label('0:00',13);self.total=label('0:00',13)
        for w in [self.elapsed,self.slider,self.total]:seek.addWidget(w)
        l.addLayout(seek)
        controls=QHBoxLayout();l.addLayout(controls)
        self.action=btn('',self.toggle)
        self.auto=QCheckBox(t('Play continuously','تشغيل متواصل'));self.auto.setChecked(True)
        for w in [btn(t('Previous','السابق'),lambda:self.move(-1)),self.action,btn(t('Next','التالي'),lambda:self.move(1)),btn(t('Stop','إيقاف'),self.stop),self.auto]:controls.addWidget(w)
        vol=QSlider(Qt.Horizontal);vol.setRange(0,100);vol.setValue(70);vol.setMaximumWidth(96);vol.valueChanged.connect(lambda n:self.out.setVolume(n/100))
        controls.addWidget(label(t('Volume','الصوت'),13));controls.addWidget(vol)
        self.player.durationChanged.connect(self.length);self.player.positionChanged.connect(self.position)
        self.player.playbackStateChanged.connect(self.state)
        self.player.errorOccurred.connect(self.error)
        self.player.mediaStatusChanged.connect(self.media,Qt.QueuedConnection)
        self.chapters.currentRowChanged.connect(self.select)
        self.chapters.itemDoubleClicked.connect(lambda _:self.start())
        self.chapters.setCurrentRow(0);self.state()
    def select(self,i):
        if i<0:return
        self.stop();self.i=i;a,e,lines=book[i]
        self.title.setText(f'{a}   ·   {e}')
        content='  '.join(f'{line} ﴿{str(n).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩"))}﴾' for n,line in enumerate(lines,1))
        self.text.setHtml('<div dir="rtl" style="line-height:114%">'+content+'</div>')
        self.text.verticalScrollBar().setValue(0)
        self.status.setText(self.t(f'Surah {i+1} of 114   ·   {len(lines)} verses',f'السورة {i+1} من 114   ·   عدد الآيات {len(lines)}'))
    def state(self,*args):
        self.action.setText(self.t('Pause','إيقاف مؤقت') if self.player.isPlaying() else self.t('Play','تشغيل'))
    def length(self,v):
        self.slider.setRange(0,v);self.total.setText(duration(v))
    def position(self,v):
        if not self.slider.isSliderDown():self.slider.setValue(v)
        self.elapsed.setText(duration(v))
    def stop(self):
        self.player.stop();self.player.setSource(QUrl());self.position(0);self.length(0);self.status.clear();self.state()
    def start(self):
        self.owner.stop()
        self.status.setText(self.t('Connecting…','جارٍ الاتصال…'))
        self.player.setSource(QUrl(base+f'{self.i+1:03}.mp3'));self.player.play()
    def toggle(self):
        if self.player.isPlaying():self.player.pause()
        elif self.player.playbackState()==QMediaPlayer.PausedState:self.owner.stop();self.player.play()
        else:self.start()
    def move(self,n):
        if 0<=self.i+n<114:
            self.chapters.setCurrentRow(self.i+n);self.start()
    def error(self,*args):
        self.status.setText(self.t('Stream unavailable. Check internet and press Play to retry.','تعذر تشغيل التلاوة. تحقق من الإنترنت ثم أعد المحاولة.'));self.state()
    def media(self,s):
        if s==QMediaPlayer.EndOfMedia:
            if self.auto.isChecked() and self.i<113:
                if self.player.mediaStatus()==QMediaPlayer.EndOfMedia:self.move(1)
            else:self.status.setText(self.t('Finished','اكتملت التلاوة'))
        elif s==QMediaPlayer.BufferedMedia:self.status.setText('MP3Quran   ·   '+book[self.i][1])
    def done(self,r):
        self.stop();super().done(r)
class Notice(QDialog):
    def __init__(self,owner,prayer,ar,sound):
        super().__init__(QApplication.activeModalWidget(),Qt.Tool|Qt.WindowStaysOnTopHint|Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setObjectName('notice');self.setStyleSheet('#notice{background:#171b32;border:1px solid #596195}')
        l=QVBoxLayout(self);l.setContentsMargins(20,16,20,16);l.setSpacing(12)
        l.addWidget(label('وقت' if ar else 'Waqt',16,'#bec5ff'))
        l.addWidget(label(('حان وقت صلاة ' if ar else 'Time for ')+prayer,21,'white',600))
        l.addWidget(label(owner.loc[0],14))
        self.button=btn(('إيقاف الأذان' if ar else 'Stop Adhan') if sound else ('إغلاق' if ar else 'Dismiss'),owner.stop)
        self.button.setStyleSheet('background:#e1e4ff;color:#101528;font-weight:bold;padding:10px;border-radius:10px')
        l.addWidget(self.button);self.setMinimumWidth(320);self.adjustSize()
        rect=QApplication.primaryScreen().availableGeometry()
        self.move(rect.right()-self.width()-16,rect.bottom()-self.height()-16)
        self.finished.connect(lambda _:owner.stop() if owner.notice is self else None)
        self.expiry=QTimer(self);self.expiry.setSingleShot(True);self.expiry.timeout.connect(self.close)
        self.expiry.start(185000 if sound and not owner.custom else 20000 if not sound else 1800000)

