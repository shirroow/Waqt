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
from night import theme,dark,label,Sky
from providers import providers,extra,sites
import updates,winsound
options=prefs.with_name('WaqtSettings.json')
def button(s,fn):
    w=QPushButton(s)
    w.clicked.connect(fn)
    w.setCursor(Qt.PointingHandCursor)
    return w
def clock(t):return t.strftime('%I:%M %p').lstrip('0')
class Window(QWidget):
    checked=Signal(str)
    def checkUpdates(self):
        if self.checking:return
        self.checking=True
        def run():
            try:msg=updates.check()
            except Exception:msg='Check failed • will retry later'
            self.checked.emit(msg)
        threading.Thread(target=run,daemon=True).start()
    def checkedDone(self,msg):
        self.checking=False;self.updateStatus=msg
        if msg.startswith('Update ready'):self.tray.showMessage('Waqt',msg)
    def play(self):
        path=Path(self.custom)
        if not path.is_file():path=root/'adhan.wav'
        try:winsound.PlaySound(str(path),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
        except RuntimeError:self.tray.showMessage('Waqt','Unable to play Adhan. Check your audio settings.')
    def stop(self):winsound.PlaySound(None,0)
    received=Signal(int,object,int)
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Waqt')
        self.resize(906,746);dark(self)
        try:self.sound,self.custom,self.auto=json.loads(options.read_text())
        except Exception:self.sound,self.custom,self.auto=True,'',True
        self.checked.connect(self.checkedDone);self.checking=False;self.updateStatus='Waiting for first check'
        self.updater=QTimer(self);self.updater.timeout.connect(lambda:self.checkUpdates() if self.auto else None)
        self.updater.start(21600000)
        if self.auto and '--test' not in sys.argv:QTimer.singleShot(2000,self.checkUpdates)
        try:self.loc,self.alert=json.loads(prefs.read_text())
        except Exception:self.loc,self.alert=['Makkah, Saudi Arabia',21.3891,39.8579,'Asia/Riyadh'],True
        self.serial=0;self.last=None
        box=QVBoxLayout(self);box.setContentsMargins(30,20,30,18);box.setSpacing(14)
        top=QHBoxLayout();box.addLayout(top)
        top.addWidget(label('☾  Waqt',27,'black',650));top.addStretch()
        self.city=button('',self.location);top.addWidget(self.city)
        top.addWidget(button('Calendar',self.calendar));top.addWidget(button('Settings',self.settings));top.addWidget(button('Support',self.support))
        sky=Sky();sky.setMinimumSize(690,200);box.addWidget(sky)
        panel=QVBoxLayout(sky);panel.setContentsMargins(26,17,20,19)
        self.date=label('',14,'#dddddd');self.next=label('',39,'white',600);self.left=label('',19,'#eeeeee')
        for w in [self.date,self.next,self.left]:panel.addWidget(w)
        mid=QHBoxLayout();box.addLayout(mid,1);mid.setSpacing(36)
        grid=QGridLayout();mid.addLayout(grid,5)
        grid.addWidget(label('Prayer times',21,'black',600),0,0)
        self.now=label('',14,'#555555');grid.addWidget(self.now,0,1,Qt.AlignRight)
        self.rows=[]
        for i,n in enumerate(names,1):
            a,b=label(n,18),label('',18)
            grid.addWidget(a,i,0);grid.addWidget(b,i,1,Qt.AlignRight);self.rows.append((a,b))
        line=QFrame();line.setFrameShape(QFrame.VLine);line.setStyleSheet('color:#333338');mid.addWidget(line)
        side=QVBoxLayout();mid.addLayout(side,5)
        self.night=label('',15);self.night.setMinimumHeight(51);self.qibla=label('',15)
        self.verse=label('',17);self.verse.setWordWrap(True);self.verse.setMinimumHeight(72);self.verse.setFont(QFont('Georgia'))
        self.ref=label('',13,'#606060')
        for w in [label('Night timings',20,'black',600),self.night,self.qibla,label('Verse of the day',20,'black',600),self.verse,self.ref]:side.addWidget(w)
        foot=QHBoxLayout();box.addLayout(foot)
        self.status=label('',12,'#555555');foot.addWidget(self.status);foot.addStretch()
        foot.addWidget(button('Refresh',self.refresh));foot.addWidget(button('Credits',self.credits))
        pix=QPixmap(64,64);pix.fill(Qt.transparent);p=QPainter(pix);p.setRenderHint(QPainter.Antialiasing);p.setBrush(Qt.white);p.drawEllipse(2,2,60,60);p.setBrush(Qt.black);p.drawEllipse(17,6,40,40);p.end()
        self.setWindowIcon(QIcon(pix));self.tray=QSystemTrayIcon(self.windowIcon(),self)
        m=QMenu(self);m.addAction('Show Waqt',self.open);m.addAction('Stop Adhan',self.stop);m.addAction('Quit',QApplication.quit);self.tray.setContextMenu(m)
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
        self.city.setText(self.loc[0].split(',')[0][:24]+'   ⌄');self.city.setToolTip(str(self.loc))
        self.qibla.setText('Qibla    %.1f° clockwise from true north'%bearing(*self.loc[1:3]))
        ref,s=verses[self.d.toordinal()%len(verses)];self.verse.setText('“'+s+'”');self.ref.setText('Quran '+ref+'   ·   English meaning')
        h=Gregorian.fromdate(self.d).to_hijri()
        self.date.setText(self.d.strftime('%A, %d %B %Y')+f'    /    {h.day} {h.month_name()} {h.year} AH')
        self.times=[]
        try:self.times=[schedule(self.loc,self.d+i*day,0) for i in (-1,0,1)]
        except Exception:pass
        self.apply(self.serial,self.times,0);self.refresh()
    def refresh(self):
        self.serial+=1
        token,loc,d=self.serial,self.loc,self.d
        self.status.setText('Checking online schedules…')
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
        self.status.setText(provider+'   /   Muslim World League   /   '+self.loc[3])
        self.tick()
    def tick(self):
        now=datetime.now(self.zone)
        if now.date()!=self.d:self.load();return
        self.now.setText(now.strftime('%H:%M:%S'))
        if not self.times:
            self.next.setText('Times unavailable');self.left.setText('Check location or consult a local mosque.')
            self.night.setText('—')
            for i,(a,b) in enumerate(self.rows):a.setText(names[i]);b.setText('—')
            return
        prev,t,tom=self.times
        events=sorted((x.timestamp(),n,x) for group in self.times for n,x in zip(names,group))
        stamp,n,x=next(v for v in events if v[0]>now.timestamp())
        self.next.setText(n+'   '+clock(x))
        self.left.setText('Next prayer in   '+str(timedelta(seconds=math.ceil(stamp-now.timestamp()))))
        self.tray.setToolTip(self.next.text()+' • '+self.left.text())
        for i,(a,b) in enumerate(self.rows):
            active=t[i]==x
            a.setText(names[i]+('    ✦' if active else ''));b.setText(clock(t[i]))
            for w in (a,b):w.setStyleSheet('font-size:18px;'+('font-weight:700;color:white' if active else 'color:#bdbdc6'))
        start,end=(prev[3],t[0]) if now<t[0] else (t[3],tom[0])
        def night(f):return clock(datetime.fromtimestamp(start.timestamp()+(end.timestamp()-start.timestamp())*f,self.zone))
        self.night.setText('Islamic midnight     '+night(.5)+'\nTahajjud · final third     '+night(2/3)+' – '+clock(end))
        for s,name,_ in events:
            if self.alert and 0<=now.timestamp()-s<60 and self.last!=s:
                self.last=s
                if self.sound:self.play()
                self.tray.showMessage('Waqt • '+name,'It is time for '+name+' in '+self.loc[0])
    def dialog(self,title):
        d=QDialog(self);dark(d);d.setWindowTitle(title);d.setMinimumWidth(440);l=QVBoxLayout(d);l.setSpacing(12);l.setContentsMargins(23,20,23,20);l.addWidget(label(title,22,'black',600));return d,l
    def save(self):prefs.write_text(json.dumps([self.loc,self.alert]))
    def location(self):
        d,l=self.dialog('Change location')
        cities=json.loads((root/'cities.json').read_text())
        def norm(s):return unicodedata.normalize('NFKD',s.casefold()).encode('ascii','ignore').decode()
        keys=[norm(c[0]) for c in cities]
        search=QLineEdit();search.setPlaceholderText('Search city or country');l.addWidget(search)
        results=QListWidget();l.addWidget(results)
        coords=[]
        for title,value,limit in zip(['Latitude','Longitude'],self.loc[1:3],[90,180]):
            w=QDoubleSpinBox();w.setRange(-limit,limit);w.setDecimals(6);w.setValue(value);w.setPrefix(title+'    ');coords.append(w);l.addWidget(w)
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
        cal=QCalendarWidget();cal.setSelectedDate(QDate(self.d.year,self.d.month,self.d.day));cal.setMinimumDate(QDate(1925,1,1));cal.setMaximumDate(QDate(2077,1,1))
        weekend=QTextCharFormat();weekend.setForeground(QColor('#ceced6'))
        for weekday in (Qt.Saturday,Qt.Sunday):cal.setWeekdayTextFormat(weekday,weekend)
        cal.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        l.addWidget(cal);out=label('',18);l.addWidget(out)
        def update():
            h=Gregorian.fromdate(cal.selectedDate().toPython()).to_hijri()
            out.setText(f'{h.day} {h.month_name()} {h.year} AH')
        cal.selectionChanged.connect(update);update()
        def shift(step):
            h=Gregorian.fromdate(cal.selectedDate().toPython()).to_hijri()
            y,m=divmod(h.year*12+h.month-1+step,12)
            try:
                g=Hijri(y,m+1,1).to_gregorian()
                cal.setSelectedDate(QDate(g.year,g.month,g.day))
            except (ValueError,OverflowError):pass
        row=QHBoxLayout();l.addLayout(row)
        row.addWidget(button('Previous Hijri month',lambda:shift(-1)))
        row.addWidget(button('Next Hijri month',lambda:shift(1)))
        l.addWidget(label('Umm al-Qura dates may differ from local sightings.'));d.exec()
    def settings(self):
        d,l=self.dialog('Settings');a=QCheckBox('Adhan notifications • Windows banners');a.setChecked(self.alert);l.addWidget(a)
        sound=QCheckBox('Play Adhan with prayer notifications');sound.setChecked(self.sound);l.addWidget(sound)
        selected=label(Path(self.custom).name or 'Included Adhan • Adam-synagda');l.addWidget(selected)
        before=self.custom
        def choose():
            f,_=QFileDialog.getOpenFileName(d,'Choose a recording','','PCM WAV (*.wav)')
            if f:self.custom=f;selected.setText(Path(f).name)
        def reset():
            self.custom='';selected.setText('Included Adhan • Adam-synagda')
        row=QHBoxLayout();l.addLayout(row)
        for name,fn in [('Play',self.play),('Stop',self.stop),('Choose WAV',choose),('Reset',reset)]:row.addWidget(button(name,fn))
        d.finished.connect(lambda _:self.stop())
        auto=QCheckBox('Download updates automatically from shirroow/Waqt');auto.setChecked(self.auto);l.addWidget(auto)
        status=label(self.updateStatus,13);l.addWidget(status);self.checked.connect(status.setText)
        def check():
            status.setText('Checking GitHub Releases…');self.checkUpdates()
        l.addWidget(button('Check for updates   •   v'+updates.version,check))
        b=QCheckBox('Start in the tray when I sign in to Windows');l.addWidget(b)
        key=r'Software\Microsoft\Windows\CurrentVersion\Run'
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key) as k:b.setChecked(bool(winreg.QueryValueEx(k,'Waqt')[0]))
        except OSError:pass
        l.addWidget(label('Close to minimize to the tray. Right-click the tray icon to quit.'))
        l.addWidget(button('Save',d.accept))
        if d.exec():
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
        links=' • '.join('<a href="https://'+url+'">'+provider+'</a>' for provider,url in zip(providers[4:],sites[3:]))
        w=QLabel("""Prayer times by <a href="https://aladhan.com/prayer-times-api">Aladhan</a><br>
        Powered by <a href="https://islamcave.com">IslamCave</a> and <a href="https://sitp.app/en/docs">SITP</a> as backups<br>"""+links+"""<br><br>
        Adhan by <a href="https://commons.wikimedia.org/wiki/File:Beautiful_adhan.ogg">Adam-synagda</a> (CC0) • Converted to WAV with FFmpeg<br>
        Updates from <a href="https://github.com/shirroow/Waqt/releases">shirroow/Waqt</a><br><br>
        Offline calculations by Hamid Zarrabi-Zadeh’s PrayTimes<br>
        City data from <a href="https://www.geonames.org/">GeoNames</a> via geonamescache (CC BY 4.0)<br>
        Time zones by IANA via tzdata • Calendar by HijriDate<br>
        Python • Qt for Python (PySide6) • PyInstaller<br><br>
        Verse references from the Quran with English renderings<br>
        Night fractions use Maghrib to the following Fajr.<br>
        Check local mosque times for regional differences.""");w.setWordWrap(True);w.setFixedWidth(510);w.setOpenExternalLinks(True);l.addWidget(w);d.exec()
if __name__=='__main__':
    updates.redirect()
    app=QApplication(sys.argv);app.setStyle('Fusion');app.setQuitOnLastWindowClosed(False)
    theme(app)
    window=Window()
    if '--test' in sys.argv:
        window.show();app.processEvents();assert window.times
        window.status.setText('Offline estimate   /   Muslim World League   /   '+window.loc[3])
        window.layout().activate()
        window.grab().save('preview.png')
        for fn in (window.calendar,window.settings,window.support,window.credits,window.location):
            QTimer.singleShot(180,lambda:(app.activeModalWidget().grab().save(fn.__name__+'.png'),app.activeModalWidget().reject()))
            fn()
        sys.exit(0)
    if '--tray' not in sys.argv or not QSystemTrayIcon.isSystemTrayAvailable():window.show()
    app.exec()

