from PySide6.QtWidgets import *
from PySide6.QtCore import *
from pathlib import Path
import os,sys,json
from night import dark
file=Path(os.environ['APPDATA'])/'WaqtLanguage.json'
test='--test' in sys.argv
try:ar=json.loads(file.read_text())=='ar'
except Exception:ar=QLocale.system().language()==QLocale.Arabic
if test:ar='--arabic' in sys.argv
words=dict(zip('Fajr Dhuhr Asr Maghrib Isha'.split(),'الفجر الظهر العصر المغرب العشاء'.split()))
words.update({
'Waqt':'وقت','Quran':'القرآن الكريم','Calendar':'التقويم','Location':'الموقع','Refresh':'تحديث','Settings':'الإعدادات','Support':'الدعم','Credits':'المصادر والشكر','Prayer times':'مواقيت الصلاة','Night timings':'أوقات الليل','Islamic midnight':'منتصف الليل الشرعي','Final third':'الثلث الأخير','Qibla':'القبلة','Verse of the day':'آية اليوم','Show Waqt':'إظهار وقت','Stop Adhan':'إيقاف الأذان','Quit':'خروج',
'Morning & day':'النهار','Evening':'المساء','Night':'الليل','Local time':'التوقيت المحلي','Checking online schedules…':'جارٍ تحديث المواقيت…','Offline estimate':'حساب محلي','Offline · last available schedule':'آخر مواقيت متاحة','Muslim World League':'رابطة العالم الإسلامي','Times unavailable':'المواقيت غير متاحة','Check location or consult a local mosque.':'تحقق من الموقع أو راجع المسجد المحلي.',
'Change location':'تغيير الموقع','Search city or country':'ابحث عن مدينة أو دولة','Latitude':'خط العرض','Longitude':'خط الطول','Online checks share coordinates with the listed prayer services.':'تُرسَل الإحداثيات إلى خدمات المواقيت عند التحديث عبر الإنترنت.','Use location':'اعتماد الموقع','Custom location':'موقع مخصص','Hijri calendar':'التقويم الهجري','Today':'اليوم','Previous Hijri month':'الشهر الهجري السابق','Next Hijri month':'الشهر الهجري التالي','Umm al-Qura dates may differ from local sightings.':'قد تختلف تواريخ أم القرى عن الرؤية المحلية.',
'Adhan notifications':'تنبيهات الصلاة','Play Adhan with prayer notifications':'تشغيل الأذان مع التنبيهات','Included Adhan • Adam-synagda':'الأذان المرفق • Adam-synagda','Choose a recording':'اختر تسجيلاً','Play':'تشغيل','Stop':'إيقاف','Choose WAV':'اختيار ملف WAV','Reset':'استعادة الافتراضي','Download updates automatically from shirroow/Waqt':'البحث عن التحديثات وتنزيلها تلقائيًا من GitHub','Waiting for first check':'بانتظار أول فحص','Checking GitHub Releases…':'جارٍ البحث عن التحديثات…','Check for updates':'البحث عن تحديثات','Install update and exit':'تثبيت التحديث والخروج','Start in the tray when I sign in to Windows':'التشغيل في الخلفية عند تسجيل الدخول إلى ويندوز','Close to minimize to the tray. Right-click the tray icon to quit.':'يستمر التطبيق في الخلفية عند الإغلاق. للخروج انقر بزر الفأرة الأيمن على الأيقونة.','Save':'حفظ','Support Waqt':'دعم وقت','“A small act of kindness can make someone’s day a little easier.”':'«عمل خير صغير قد يخفف عن أحدهم أعباء يومه.»','Buy me a coffee  ↗':'ادعم المشروع  ↗','Up to date':'لديك أحدث إصدار','Check failed • will retry later':'تعذّر الفحص، سنحاول لاحقًا','Update ready • install from Settings':'التحديث جاهز للتثبيت من الإعدادات','Notifications':'التنبيهات','Makkah':'مكة المكرمة','Anuradhapura':'أنورادابورا',
'Language after restart':'اللغة بعد إعادة التشغيل','Test notification':'اختبار التنبيه','Check for updates again to verify Setup.':'تحقق من التحديثات مجددًا لتأكيد ملف التثبيت.'})
def tr(s):return words.get(s,s) if ar else s
def apply():
    QApplication.setLayoutDirection(Qt.RightToLeft if ar else Qt.LeftToRight)
    if ar:QLocale.setDefault(QLocale('ar_SA'))
def save(value):file.write_text(json.dumps('ar' if value else 'en'))
class Welcome(QDialog):
    def __init__(self):
        super().__init__();dark(self);self.setWindowTitle('Waqt  ·  وقت');self.setMinimumWidth(490)
        l=QVBoxLayout(self);l.setSpacing(17);l.setContentsMargins(28,24,28,26)
        self.lang=QComboBox();self.lang.addItems(['English','العربية']);self.lang.setCurrentIndex(int(ar))
        self.head=QLabel();self.head.setStyleSheet('font-size:26px;font-weight:600')
        self.alert=QCheckBox();self.sound=QCheckBox();self.auto=QCheckBox()
        self.alert.toggled.connect(self.sound.setEnabled);self.sound.setEnabled(False)
        self.note=QLabel();self.note.setWordWrap(True);self.note.setStyleSheet('color:#bac0d9')
        self.ok=QPushButton();self.ok.clicked.connect(self.accept)
        self.ok.setStyleSheet('background:#4754bb;color:white;font-weight:bold;padding:12px')
        for w in (self.head,self.lang,self.alert,self.sound,self.auto,self.note,self.ok):l.addWidget(w)
        self.lang.currentIndexChanged.connect(self.render);self.render(self.lang.currentIndex())
    def render(self,a):
        self.setLayoutDirection(Qt.RightToLeft if a else Qt.LeftToRight)
        self.head.setText('مرحبًا بك في وقت' if a else 'Welcome to Waqt')
        self.alert.setText('تفعيل تنبيهات الصلاة' if a else 'Show prayer notifications')
        self.sound.setText('تشغيل الأذان مع التنبيهات' if a else 'Play Adhan with notifications')
        self.auto.setText('البحث عن التحديثات وتنزيلها تلقائيًا' if a else 'Automatically check for and download updates')
        self.note.setText('يمكنك تغيير هذه الخيارات في الإعدادات. لن يبدأ التثبيت إلا بموافقتك.' if a else 'Change these choices in Settings at any time. You decide when to install updates.')
        self.ok.setText('متابعة' if a else 'Continue')
def onboarding(prefs,options):
    global ar
    if test or file.exists():apply();return
    d=Welcome()
    if not d.exec():sys.exit(0)
    ar=bool(d.lang.currentIndex())
    try:loc=json.loads(prefs.read_text())[0]
    except Exception:loc=['Makkah, Saudi Arabia',21.3891,39.8579,'Asia/Riyadh']
    try:custom=json.loads(options.read_text())[1]
    except Exception:custom=''
    prefs.write_text(json.dumps([loc,d.alert.isChecked()]))
    options.write_text(json.dumps([d.alert.isChecked() and d.sound.isChecked(),custom,d.auto.isChecked()]))
    save(ar);apply()

