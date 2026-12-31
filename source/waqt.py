import os,sys,json,math,threading,winreg,unicodedata
from datetime import datetime,date,time,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo,available_timezones
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from praytimes import PrayTimes
from hijridate import Gregorian,Hijri
from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtCore import *
root=Path(__file__).parent
prefs=Path(os.getenv('APPDATA'))/'Waqt.json'
names='Fajr Dhuhr Asr Maghrib Isha'.split()
day=timedelta(days=1)
verses=[
('94:5','For indeed, with hardship comes ease.'),
('112:1','Say, “He is Allah, One.”'),
('93:5','Your Lord will surely give to you, and you will be pleased.'),
('55:13','Which of your Lord’s blessings will you both deny?'),
('53:39','A person will have only what they strive for.'),
('99:7','Whoever does an atom’s weight of good will see it.'),
('2:152','Remember Me and I will remember you. Be grateful to Me and do not deny Me.'),
('1:5','You alone we worship, and You alone we ask for help.'),
('93:9','So do not oppress the orphan.'),
('94:8','And turn your longing to your Lord.'),
('55:60','Is the reward of goodness anything but goodness?'),
('97:3','The Night of Decree is better than a thousand months.'),
('1:6','Guide us along the straight path.'),
('93:11','And speak of the blessings of your Lord.')]
def schedule(loc,d,source):
    _,a,b,z=loc
    zone=ZoneInfo(z)
    def parse(s):
        if 'T' in s:return datetime.fromisoformat(s).astimezone(zone)
        return datetime.combine(d,time.fromisoformat(s),zone)
    if not source:
        p=PrayTimes()
        p.calcMethod='MWL'
        p.adjust({'highLats':'AngleBased','maghrib':'0 min','fajr':18,'isha':17})
        off=datetime.combine(d,time(12),zone).utcoffset().total_seconds()/3600
        data=p.getTimes(d,(a,b),off)
    elif source>=4:data=extra(source,a,b,z,d)
    else:
        args=dict(latitude=a,longitude=b)
        if source==1:
            url='https://api.aladhan.com/v1/timings/'+d.strftime('%d-%m-%Y')
            args.update(method=3,iso8601='true',timezonestring=z)
        elif source==2:
            url='https://islamcave.com/api/prayer-times'
            args.update(method='MWL',date=d,timezone=z,attribution='islamcave.com')
        else:
            url='https://api.sitp.app/api/v1/prayer-times/'
            args.update(method='mwl',date_str=d,timezone_str=z,apply_zone_rules='false')
        req=Request(url+'?'+urlencode(args),headers={'User-Agent':'Waqt/1.0 (Windows desktop prayer timetable)','Accept':'application/json'})
        with urlopen(req,timeout=5) as r:j=json.load(r)
        if source==1:data={k.lower():v for k,v in j['data']['timings'].items()}
        elif source==2:data=j['data']['times']
        else:
            if j['date']!=str(d):raise ValueError()
            data=j
    t=[parse(data[n.lower()]) for n in names]
    if t[-1]<t[-2]:t[-1]+=day
    if t[1].date()!=d or t!=sorted(t) or len(set(t))<5:raise ValueError()
    if source:
        if not 9<=t[1].hour<=15:raise ValueError('Unexpected noon')
        if source>=4:
            try:ref=schedule(loc,d,0)
            except Exception:ref=None
            if ref and any(abs((u-v).total_seconds())>2700 for u,v in zip(t,ref)):raise ValueError('Inconsistent timezone')
    return t
def bearing(a,b):
    p,q,l=map(math.radians,(a,21.42249,39.8262-b))
    return math.degrees(math.atan2(math.sin(l),math.cos(p)*math.tan(q)-math.sin(p)*math.cos(l)))%360
from brand import Intro,Tool,toolbar,icon
from night import theme,dark,label as rawlabel,Sky
import language as lang
from language import tr
from countdown import Countdown
from reader import Reader,Notice,verse as arabic_verse
def label(text,*args):
    w=rawlabel(tr(text),*args)
    if lang.ar:w.setStyleSheet(w.styleSheet()+";font-family:'Segoe UI';font-style:normal")
    return w
from providers import providers,extra,sites
import updates,winsound
options=prefs.with_name('WaqtSettings.json')
display=prefs.with_name('WaqtDisplay.json')
def button(s,fn):
    w=QPushButton(tr(s))
    w.clicked.connect(fn)
    w.setCursor(Qt.PointingHandCursor)
    return w
def clock(t):return t.strftime('%H:%M') if lang.ar else t.strftime('%I:%M %p').lstrip('0')
class Window(QWidget):
    checked=Signal(str)
    def checkUpdates(self):
        if self.checking:return
        self.checking=True
        def run():
            try:msg=updates.check()
            except Exception:msg='Check failed • will retry later'
            self.checked.emit(tr(msg))
        threading.Thread(target=run,daemon=True).start()
    def checkedDone(self,msg):
        self.checking=False;self.updateStatus=tr(msg)
        if updates.pending:self.tray.showMessage('Waqt',msg)
    def listen(self):
        if self.reader is None:self.reader=Reader(self,lang.ar)
        self.reader.showNormal();self.reader.raise_();self.reader.activateWindow()
    def notify(self,name,preview=None):
        self.stop()
        sound=self.sound if preview is None else preview
        if sound:self.play()
        self.notice=Notice(self,tr(name),lang.ar,sound);self.notice.show();self.notice.raise_()
    def play(self):
        if self.reader and self.reader.player.isPlaying():self.reader.player.pause()
        path=Path(self.custom)
        if not path.is_file():path=root/'adhan.wav'
        try:winsound.PlaySound(str(path),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
        except RuntimeError:self.tray.showMessage('Waqt','Unable to play Adhan. Check your audio settings.')
    def stop(self):
        winsound.PlaySound(None,0)
        if self.notice:
            old=self.notice;self.notice=None;old.hide();old.deleteLater()
    received=Signal(int,object,int)
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Waqt');self.notice=None;self.reader=None
        self.resize(980,735);dark(self)
        try:self.sound,self.custom,self.auto=json.loads(options.read_text())
        except Exception:self.sound,self.custom,self.auto=False,'',False
        self.checked.connect(self.checkedDone);self.checking=False;self.updateStatus=tr('Waiting for first check')
        self.updater=QTimer(self);self.updater.timeout.connect(lambda:self.checkUpdates() if self.auto else None)
        self.updater.start(21600000)
        if self.auto and '--test' not in sys.argv:QTimer.singleShot(2000,lambda:self.checkUpdates() if self.auto else None)
        try:self.loc,self.alert=json.loads(prefs.read_text())
        except Exception:self.loc,self.alert=['Makkah, Saudi Arabia',21.3891,39.8579,'Asia/Riyadh'],False
        self.serial=0;self.last=None
        if '--test' in sys.argv:self.loc,self.alert=['Anuradhapura, Sri Lanka',8.3114,80.4037,'Asia/Colombo'],False
        self.mode=-1;self.setAttribute(Qt.WA_StyledBackground,True)
        box=QVBoxLayout(self);box.setContentsMargins(28,16,28,14);box.setSpacing(14)
        top=QHBoxLayout();box.addLayout(top)
        mark=QLabel();mark.setPixmap(QIcon(str(root/'Waqt.ico')).pixmap(44,44));top.addWidget(mark)
        top.addWidget(label('Waqt',27,'black'));top.addSpacing(14)
        self.city=label('',15,'#bec5d9');top.addWidget(self.city);top.addStretch()
        toolbar(top,[('Location',self.location),('Quran',self.listen),('Calendar',self.calendar),('Refresh',self.refresh)])
        top.addSpacing(4);toolbar(top,[('Settings',self.settings),('Support',self.support),('Credits',self.credits)])
        sky=self.sky=Sky();sky.setMinimumSize(760,210);box.addWidget(sky)
        panel=QVBoxLayout(sky);panel.setContentsMargins(28,17,445 if lang.ar else 20,18);panel.setSpacing(3)
        self.date=label('',14,'#dfe2f3');panel.addWidget(self.date)
        self.next=label('',39,'white',600)
        self.next.setTextFormat(Qt.RichText);panel.addWidget(self.next,1)
        row=QHBoxLayout();row.setSpacing(17)
        self.left=label('',15,'#efedf9',500);self.countdown=Countdown(lang.ar)
        row.addWidget(self.left);row.addWidget(self.countdown);row.addStretch()
        panel.addLayout(row)
        mid=QHBoxLayout();box.addLayout(mid,1);mid.setSpacing(20)
        def card():
            frame=QFrame();frame.setObjectName('card');l=QVBoxLayout(frame);l.setContentsMargins(19,14,19,14);l.setSpacing(4)
            return frame,l
        prayers,grid=card();mid.addWidget(prayers,5)
        head=QHBoxLayout();head.addWidget(label('Prayer times',21,'black'));head.addStretch()
        self.now=label('',21,'#eeeefa',600);self.now.setLayoutDirection(Qt.LeftToRight);self.now.setTextFormat(Qt.RichText);head.addWidget(self.now);grid.addLayout(head)
        self.rows=[];self.bands=[]
        for n in names:
            row=QFrame();row.setObjectName('row');line=QHBoxLayout(row);line.setContentsMargins(12,4,12,4)
            glyph=QLabel();glyph.setPixmap(icon(n,'#eeeef8').pixmap(22,22));line.addWidget(glyph);line.addSpacing(6)
            a,b=label(n,18),label('',18)
            line.addWidget(a);line.addStretch();line.addWidget(b);grid.addWidget(row,1)
            self.rows.append((a,b));self.bands.append(row)
        side=QVBoxLayout();mid.addLayout(side,5);side.setSpacing(12)
        times,g=card();side.addWidget(times,5);g.addWidget(label('Night timings',20,'black'))
        self.midnight=label('',15);self.third=label('',15);self.qibla=label('',15)
        for name,w in [('Islamic midnight',self.midnight),('Final third',self.third)]:
            line=QHBoxLayout();line.addWidget(label(name,15,'#c4c6d5'));line.addStretch();line.addWidget(w);g.addLayout(line,1)
        self.qiblaRow=QWidget();self.qiblaRow.setStyleSheet('background:transparent')
        line=QHBoxLayout(self.qiblaRow);line.setContentsMargins(0,0,0,0)
        line.addWidget(label('Qibla',15,'#c4c6d5'));line.addStretch();line.addWidget(self.qibla)
        g.addWidget(self.qiblaRow,1)
        try:enabled=json.loads(display.read_text()).get('qibla') is True
        except (OSError,ValueError,AttributeError):enabled=False
        self.qiblaRow.setVisible(enabled and '--test' not in sys.argv)
        verse,g=card();side.addWidget(verse,6);g.addWidget(label('Verse of the day',20,'black'))
        self.arabic=label('',21,'#fff1c9');self.arabic.setWordWrap(True);self.arabic.setAlignment(Qt.AlignAbsolute|Qt.AlignRight|Qt.AlignVCenter)
        self.arabic.setStyleSheet("font:23px 'Amiri Quran';color:#fff0cf;background:transparent")
        g.addWidget(self.arabic,1)
        self.verse=label('',14);self.verse.setWordWrap(True);g.addWidget(self.verse)
        if lang.ar:self.verse.hide()
        self.ref=label('',13,'#606060');g.addWidget(self.ref)
        self.setWindowIcon(QIcon(str(root/'Waqt.ico')));self.tray=QSystemTrayIcon(self.windowIcon(),self)
        m=QMenu(self);m.addAction(tr('Show Waqt'),self.open);m.addAction(tr('Stop Adhan'),self.stop);m.addAction(tr('Quit'),QApplication.quit);self.tray.setContextMenu(m)
        self.tray.activated.connect(lambda r:self.open() if r==QSystemTrayIcon.Trigger else None);self.tray.show()
        self.received.connect(self.apply)
        self.timer=QTimer(self);self.timer.timeout.connect(self.tick);self.timer.start(1000)
        self.retry=QTimer(self);self.retry.timeout.connect(self.refresh)
        self.load()
    def open(self):
        self.showNormal();self.raise_();self.activateWindow()
    def closeEvent(self,e):
        if QSystemTrayIcon.isSystemTrayAvailable():e.ignore();self.hide()
        else:QApplication.quit()
    def load(self):
        self.zone=ZoneInfo(self.loc[3]);self.d=datetime.now(self.zone).date()
        self.city.setText(tr(self.loc[0].split(',')[0][:24]));self.city.setToolTip(str(self.loc))
        self.qibla.setText(('%.1f° من الشمال الحقيقي' if lang.ar else '%.1f° from true north')%bearing(*self.loc[1:3]))
        ref,s=verses[self.d.toordinal()%len(verses)];self.verse.setText('“'+s+'”');self.arabic.setText(arabic_verse(ref));self.ref.setText(('القرآن الكريم  '+ref) if lang.ar else 'Quran '+ref+'   ·   English meaning')
        h=Gregorian.fromdate(self.d).to_hijri()
        self.date.setText(self.d.strftime('%A, %d %B %Y')+f'    /    {h.day} {h.month_name()} {h.year} AH')
        if lang.ar:self.date.setText(QLocale('ar_EG').toString(QDate(self.d.year,self.d.month,self.d.day),'dddd، d MMMM yyyy')+f'   /   {h.day} {h.month_name("ar")} {h.year} هـ')
        self.times=[]
        try:self.times=[schedule(self.loc,self.d+i*day,0) for i in (-1,0,1)]
        except Exception:pass
        self.apply(self.serial,self.times,0)
        if '--test' not in sys.argv:self.refresh()
    def refresh(self):
        self.serial+=1
        token,loc,d=self.serial,self.loc,self.d
        self.scheduleInfo=tr('Checking online schedules…')
        def run():
            for src in range(1,len(providers)):
                if self.serial!=token:return
                try:ts=[schedule(loc,d+i*day,src) for i in (-1,0,1)]
                except Exception:continue
                self.received.emit(token,ts,src);return
            self.received.emit(token,None,0)
        threading.Thread(target=run,daemon=True).start()
    def apply(self,token,ts,src):
        if token!=self.serial:return
        if ts is not None:self.times=ts
        self.retry.start(3600000 if src==1 else 300000)
        provider=['Offline estimate' if ts is not None else 'Offline · last available schedule' ][0] if src==0 else providers[src]
        self.scheduleInfo=tr(provider)+'   /   '+tr('Muslim World League')+'   /   '+self.loc[3]
        self.tick()
    def setPeriod(self,mode):
        if self.mode==mode:return
        self.mode=mode;self.sky.mode=mode;self.sky.update()
        bg,card,stroke,self.selected,accent=[('#08151e','#0f2330','#203b4c','#1a5266','#92e2ff'),('#1a1019','#281924','#463044','#71394b','#ffbf98'),('#090b16','#121525','#252a41','#343564','#beb9ff')][mode]
        self.setStyleSheet(f'Window{{background:{bg}}} #card{{background:{card};border:1px solid {stroke};border-radius:18px}}')
        self.prevActive=None
    def tick(self):
        now=datetime.now(self.zone)
        if now.date()!=self.d:self.load();return
        self.now.setText(now.strftime('%H:%M')+'<span style="font-size:15px;color:#b6bcd6">:'+now.strftime('%S')+'</span>')
        if self.times:
            t=self.times[1]
            self.setPeriod(0 if t[0]<=now<t[2] else 1 if t[2]<=now<t[4] else 2)
        else:self.setPeriod(0 if 6<=now.hour<16 else 1 if 16<=now.hour<20 else 2)
        if not self.times:
            self.countdown.hide();self.next.setText(tr('Times unavailable'));self.left.setText(tr('Check location or consult a local mosque.'))
            self.midnight.setText(tr('—'));self.third.setText(tr('—'))
            for i,(a,b) in enumerate(self.rows):a.setText(tr(names[i]));b.setText(tr('—'))
            return
        prev,t,tom=self.times
        events=sorted((x.timestamp(),n,x) for group in self.times for n,x in zip(names,group))
        stamp,n,x=next(v for v in events if v[0]>now.timestamp())
        self.countdown.show()
        at=clock(x)
        if not lang.ar:
            digits,suffix=at.split()
            at=digits+'<span style="font-size:18px"> '+suffix+'</span>'
        tomorrow=x.date()>self.d
        lead=('غدًا' if lang.ar else 'Tomorrow') if tomorrow else ''
        badge='<span style="font-family:Segoe UI;font-size:15px;color:#d6d7ee">&nbsp; · &nbsp;'+lead+'</span>' if tomorrow else ''
        self.next.setText(tr(n)+'&nbsp;&nbsp;<span style="font-family:Segoe UI;font-size:33px;font-weight:500;color:#f2efff">'+at+'</span>'+badge)
        self.left.setText('الوقت المتبقي' if lang.ar else 'Starts in')
        seconds=math.ceil(stamp-now.timestamp())
        self.countdown.showTime(seconds)
        self.tray.setToolTip(tr(n)+'  '+clock(x)+'   •   '+lead+' '+str(timedelta(seconds=seconds)))
        for i,(a,b) in enumerate(self.rows):
            active=t[i]==x
            if self.prevActive!=x:
                fill=self.selected if active else 'transparent'
                self.bands[i].setStyleSheet(f'#row{{background:{fill};border-radius:12px}}')
            a.setText(tr(names[i])+('    ✦' if active and not lang.ar else ''));b.setText(clock(t[i]))
            if self.prevActive!=x:
                for w in (a,b):w.setStyleSheet('font-size:18px;'+('font-weight:700;color:white' if active else 'color:#bdbdc6'))
        self.prevActive=x
        start,end=(prev[3],t[0]) if now<t[0] else (t[3],tom[0])
        def night(f):return clock(datetime.fromtimestamp(start.timestamp()+(end.timestamp()-start.timestamp())*f,self.zone))
        self.midnight.setText(night(.5));self.third.setText(night(2/3)+' – '+clock(end))
        for s,name,_ in events:
            if self.alert and 0<=now.timestamp()-s<60 and self.last!=s:
                self.last=s
                self.notify(name)
    def dialog(self,title):
        d=QDialog(self);dark(d);d.setWindowTitle(tr(title));d.setMinimumWidth(440);l=QVBoxLayout(d);l.setSpacing(12);l.setContentsMargins(23,20,23,20);l.addWidget(label(title,22,'black',600));return d,l
    def save(self):prefs.write_text(json.dumps([self.loc,self.alert]))
    def location(self):
        d,l=self.dialog('Change location')
        cities=json.loads((root/'cities.json').read_text())
        def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))
        keys=[norm(c[0]) for c in cities]
        search=QLineEdit();search.setPlaceholderText(tr('Search city or country'));l.addWidget(search)
        results=QListWidget();l.addWidget(results)
        coords=[]
        for title,value,limit in zip(['Latitude','Longitude'],self.loc[1:3],[90,180]):
            w=QDoubleSpinBox();w.setRange(-limit,limit);w.setDecimals(6);w.setValue(value);w.setPrefix(tr(title)+'    ');coords.append(w);l.addWidget(w)
        zone=QComboBox();zone.addItems(sorted(available_timezones()));zone.setCurrentText(self.loc[3]);l.addWidget(zone)
        def find(s):
            results.clear();q=norm(s)
            for i,k in enumerate(keys):
                if q in k:
                    item=QListWidgetItem(cities[i][0]);item.setData(Qt.UserRole,i);results.addItem(item)
                    if results.count()>=100:break
        def select(item):
            if item:
                _,a,b,z=cities[item.data(Qt.UserRole)];coords[0].setValue(a);coords[1].setValue(b);zone.setCurrentText(z)
        results.currentItemChanged.connect(select);search.textChanged.connect(find);find('')
        l.addWidget(label('Online checks share coordinates with the listed prayer services.',12))
        l.addWidget(button('Use location',d.accept))
        if d.exec():
            item=results.currentItem();old=cities[item.data(Qt.UserRole)] if item else self.loc
            values=[w.value() for w in coords]+[zone.currentText()]
            self.loc=[old[0] if old[1:]==values else 'Custom location']+values;self.save();self.load()
    def calendar(self):
        d,l=self.dialog('Hijri calendar')
        d.setMinimumWidth(540)
        cal=QCalendarWidget();cal.setMinimumHeight(328);cal.setGridVisible(False)
        cal.setStyleSheet('QCalendarWidget QAbstractItemView{font-size:18px} QCalendarWidget QToolButton{font-size:17px;padding:10px}');cal.setSelectedDate(QDate(self.d.year,self.d.month,self.d.day));cal.setMinimumDate(QDate(1925,1,1));cal.setMaximumDate(QDate(2077,1,1))
        weekend=QTextCharFormat();weekend.setForeground(QColor('#ceced6'))
        for weekday in (Qt.Saturday,Qt.Sunday):cal.setWeekdayTextFormat(weekday,weekend)
        cal.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        l.addWidget(cal);out=label('',18);l.addWidget(out)
        def update():
            h=Gregorian.fromdate(cal.selectedDate().toPython()).to_hijri()
            if lang.ar:out.setText(QLocale('ar_EG').toString(cal.selectedDate(),'ddd، d MMM yyyy')+f'   ·   {h.day} {h.month_name("ar")} {h.year} هـ');return
            out.setText(cal.selectedDate().toString('ddd, d MMM yyyy')+f'   ·   {h.day} {h.month_name()} {h.year} AH')
        cal.selectionChanged.connect(update);update()
        def shift(step):
            h=Gregorian.fromdate(cal.selectedDate().toPython()).to_hijri()
            y,m=divmod(h.year*12+h.month-1+step,12)
            try:
                g=Hijri(y,m+1,1).to_gregorian()
                cal.setSelectedDate(QDate(g.year,g.month,g.day))
            except (ValueError,OverflowError):pass
        row=QHBoxLayout();l.addLayout(row)
        row.addWidget(button('Today',lambda:cal.setSelectedDate(QDate(self.d.year,self.d.month,self.d.day))))
        row.addWidget(button('Previous Hijri month',lambda:shift(-1)))
        row.addWidget(button('Next Hijri month',lambda:shift(1)))
        l.addWidget(label('Umm al-Qura dates may differ from local sightings.'));d.exec()
    def settings(self):
        d,l=self.dialog('Settings');a=QCheckBox(tr('Adhan notifications'));a.setChecked(self.alert);l.addWidget(a)
        locale=QComboBox();locale.addItems(['English','العربية']);locale.setCurrentIndex(int(lang.ar))
        qibla=QCheckBox('إظهار اتجاه القبلة من الشمال الحقيقي' if lang.ar else 'Show Qibla bearing from true north')
        qibla.setChecked(not self.qiblaRow.isHidden())
        qibla.setToolTip('يُحسب من الموقع المحدد، ولا يتتبع اتجاه الجهاز.' if lang.ar else 'Calculated from the selected location. Does not track which way the laptop faces.')
        l.addWidget(qibla)
        fmt=QHBoxLayout();fmt.addWidget(label('Language after restart'));fmt.addWidget(locale);l.addLayout(fmt)
        sound=QCheckBox(tr('Play Adhan with prayer notifications'));sound.setChecked(self.sound);l.addWidget(sound)
        selected=label(Path(self.custom).name or tr('Included Adhan • Adam-synagda'));l.addWidget(selected)
        before=self.custom
        def choose():
            f,_=QFileDialog.getOpenFileName(d,'Choose a recording','','PCM WAV (*.wav)')
            if f:self.custom=f;selected.setText(Path(f).name)
        def reset():
            self.custom='';selected.setText(tr('Included Adhan • Adam-synagda'))
        row=QHBoxLayout();l.addLayout(row)
        for name,fn in [('Play',self.play),('Stop',self.stop),('Choose WAV',choose),('Reset',reset)]:row.addWidget(button(name,fn))
        l.addWidget(button('Test notification',lambda:self.notify(names[0],sound.isChecked())))
        d.finished.connect(lambda _:self.stop())
        auto=QCheckBox(tr('Download updates automatically from shirroow/Waqt'));auto.setChecked(self.auto);l.addWidget(auto)
        status=label(self.updateStatus,13);l.addWidget(status);self.checked.connect(status.setText)
        def check():
            status.setText(tr('Checking GitHub Releases…'));self.checkUpdates()
        l.addWidget(button(tr('Check for updates')+'   •   v'+updates.version,check))
        install=button('Install update and exit',lambda:None)
        install.setVisible(bool(updates.pending));l.addWidget(install)
        d.finished.connect(lambda _:self.checked.disconnect(status.setText))
        def runSetup():
            if updates.install():d.reject();QApplication.quit()
            else:status.setText(tr('Check for updates again to verify Setup.'))
        install.clicked.connect(runSetup)
        def ready(msg):install.setVisible(bool(updates.pending))
        self.checked.connect(ready);d.finished.connect(lambda _:self.checked.disconnect(ready))
        b=QCheckBox(tr('Start in the tray when I sign in to Windows'));l.addWidget(b)
        key=r'Software\Microsoft\Windows\CurrentVersion\Run'
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key) as k:b.setChecked(bool(winreg.QueryValueEx(k,'Waqt')[0]))
        except OSError:pass
        l.addWidget(label('Close to minimize to the tray. Right-click the tray icon to quit.'))
        l.addWidget(button('Save',d.accept))
        if d.exec():
            lang.save(bool(locale.currentIndex()))
            display.write_text(json.dumps({'qibla':qibla.isChecked()}))
            self.qiblaRow.setVisible(qibla.isChecked())
            self.sound=sound.isChecked();self.auto=auto.isChecked()
            options.write_text(json.dumps([self.sound,self.custom,self.auto]))
            self.alert=a.isChecked();self.save()
            try:
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER,key) as k:
                    if b.isChecked():winreg.SetValueEx(k,'Waqt',0,winreg.REG_SZ,'"'+sys.executable+'" --tray')
                    else:
                        try:winreg.DeleteValue(k,'Waqt')
                        except FileNotFoundError:pass
            except OSError:QMessageBox.warning(self,'Waqt','Windows blocked the startup change.')
        else:self.custom=before
    def support(self):
        d,l=self.dialog('Support Waqt')
        l.addWidget(label('“A small act of kindness can make someone’s day a little easier.”',16))
        l.addWidget(button('Buy me a coffee  ↗',lambda:QDesktopServices.openUrl(QUrl('https://buymeacoffee.com/shirroow'))))
        for network,address in [('BNB Smart Chain','0xf2873E24D053c4E3c602e1F466AeF77B891e8aD3'),('Solana','zbd4TDtAYzzgkHVE9dnM4Y2DejfZZZU5uEVPeBMLQfc'),('Bitcoin','bc1q53vfsuyzz4l2urw7slkm4rqkkcvp3dahnaqq26'),('Litecoin','ltc1qh6443tu8gyczpgm55yyqknt0rweknwjwkme5pl')]:
            l.addWidget(label(network,14,'black',600));w=QLineEdit(address);w.setReadOnly(True);l.addWidget(w)
        d.exec()
    def credits(self):
        d,l=self.dialog('Credits')
        l.addWidget(label(self.scheduleInfo,13,'#bac0d9'))
        links=' • '.join('<a href="https://'+url+'">'+provider+'</a>' for provider,url in zip(providers[4:],sites[3:]))
        w=QLabel("""Prayer times by <a href="https://aladhan.com/prayer-times-api">Aladhan</a><br>
        Powered by <a href="https://islamcave.com">IslamCave</a> and <a href="https://sitp.app/en/docs">SITP</a> as backups<br>"""+links+"""<br><br>
        Adhan by <a href="https://commons.wikimedia.org/wiki/File:Beautiful_adhan.ogg">Adam-synagda</a> (CC0) • Converted to WAV with FFmpeg<br>
        Updates from <a href="https://github.com/shirroow/Waqt/releases">shirroow/Waqt</a><br><br>
        Offline calculations by Hamid Zarrabi-Zadeh’s PrayTimes<br>
        City data from <a href="https://www.geonames.org/">GeoNames</a> via geonamescache (CC BY 4.0)<br>
        Time zones by IANA via tzdata • Calendar by HijriDate<br>
        Python • Qt for Python (PySide6) • PyInstaller<br><br>
        Arabic text from <a href="https://alquran.cloud">AlQuran Cloud</a> • Quran recitation by Mishary Alafasy via <a href="https://mp3quran.net">MP3Quran</a><br>
        Night fractions use Maghrib to the following Fajr.<br>
        Check local mosque times for regional differences.""");w.setWordWrap(True)
        if lang.ar:w.setText('مواقيت الصلاة من Aladhan وIslamCave وSITP<br>'+links+'<br><br>النص القرآني من AlQuran Cloud والتلاوة بصوت مشاري العفاسي عبر MP3Quran<br>الأذان بصوت Adam-synagda (CC0) • FFmpeg<br>المواقيت المحلية PrayTimes • المدن GeoNames (CC BY 4.0)<br>التقويم HijriDate • المناطق الزمنية IANA<br>Python • PySide6 • PyInstaller • GitHub shirroow/Waqt')
        w.setFixedWidth(510);w.setOpenExternalLinks(True);l.addWidget(w);d.exec()
if __name__=='__main__':
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Shirroow.Waqt')

    if '--test' not in sys.argv:
        mutex=ctypes.windll.kernel32.CreateMutexW(None,False,'Local\\ShirroowWaqt2')
        if ctypes.windll.kernel32.GetLastError()==183:
            handle=ctypes.windll.user32.FindWindowW(None,'Waqt')
            if handle:
                ctypes.windll.user32.ShowWindow(handle,9)
                ctypes.windll.user32.SetForegroundWindow(handle)
            sys.exit()
    app=QApplication(sys.argv);app.setStyle('Fusion');app.setQuitOnLastWindowClosed(False)
    QFontDatabase.addApplicationFont(str(root/'AmiriQuran.ttf'))
    theme(app);lang.onboarding(prefs,options)
    window=Window()
    if '--test' in sys.argv:
        window.show();app.processEvents();assert window.times
        window.layout().activate()
        window.grab().save('preview.png')
        window.listen();app.processEvents();window.reader.grab().save('reader.png')
        if '--stream-test' in sys.argv:
            r=window.reader
            r.out.setMuted(True)
            def progress(ms):
                if r.i==0 and 400<ms<5000 and r.player.duration()>10000:r.player.setPosition(r.player.duration()-1000)
                if r.i==1 and ms>300:app.exit(0)
            r.player.positionChanged.connect(progress)
            QTimer.singleShot(0,r.start);QTimer.singleShot(55000,lambda:app.exit(2))
            code=app.exec();r.stop();sys.exit(code)
        window.reader.close()
        welcome=lang.Welcome();welcome.show();app.processEvents();welcome.grab().save('welcome.png');welcome.close()
        window.sound=False;window.notify('Fajr');app.processEvents();window.notice.button.click();assert window.notice is None
        intro=Intro(window);intro.anim.pause();intro.frame(.68);window.grab().save('opening.png');intro.hide()
        for i in range(3):
            window.setPeriod(i);window.tick()
            window.setPeriod(i)
            for j,row in enumerate(window.bands):
                if window.rows[j][0].text()!=names[j]:row.setStyleSheet('#row{background:'+window.selected+';border-radius:12px}')
            window.grab().save(['morning.png','evening.png','night.png'][i])
        for fn in (window.calendar,window.settings,window.support,window.credits,window.location):
            QTimer.singleShot(180,lambda:(app.activeModalWidget().grab().save(fn.__name__+'.png'),app.activeModalWidget().reject()))
            fn()
        sys.exit(0)
    if '--tray' not in sys.argv or not QSystemTrayIcon.isSystemTrayAvailable():
        window.show();window.intro=Intro(window)
    app.exec()

