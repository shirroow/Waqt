from PySide6.QtWidgets import QWidget,QLabel
from PySide6.QtCore import Qt,QPointF,QTimer
from PySide6.QtGui import QPainter,QPainterPath,QColor,QPen,QPalette,QRadialGradient,QLinearGradient
import random,math,ctypes,sys
def dark(w):
    if sys.platform=='win32' and not __import__('os').getenv('QT_QPA_PLATFORM'):
        try:ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(int(w.winId())),20,ctypes.byref(ctypes.c_int(1)),4)
        except Exception:pass
def theme(app):
    pal=QPalette()
    for k,v in dict(Window='#09090b',Base='#101012',AlternateBase='#17171a',WindowText='#eeeeef',Text='#eeeeef',Button='#19191d',ButtonText='#eeeeef',Highlight='#45454b',HighlightedText='#ffffff',Link='#dedee5',ToolTipBase='#17171a',ToolTipText='#ffffff').items():pal.setColor(getattr(QPalette,k),QColor(v))
    app.setPalette(pal)
    app.setStyleSheet("""QWidget{background:#09090b;color:#ededf1;font:14px 'Segoe UI';selection-background-color:#45454b}
    QCheckBox{spacing:10px;padding:3px}
    QCheckBox::indicator{width:16px;height:16px;background:#151827;border:1px solid #9096b0;border-radius:5px}
    QCheckBox::indicator:checked{background:#8da6ff;border:3px solid #41579d}
    QCheckBox::indicator:disabled{border-color:#3a4050;background:#202229}
    QSlider::groove:horizontal{height:5px;background:#363950;border-radius:2px}
    QSlider::handle:horizontal{width:14px;background:#d9ddff;border-radius:7px;margin:-5px 0}
    QSlider::sub-page:horizontal{background:#8896ff}
    QLabel{background:transparent} QPushButton,QLineEdit,QComboBox,QDoubleSpinBox,QMenu,QListWidget{background:#151518;border:1px solid #303035;border-radius:9px;padding:8px 12px}
    QPushButton:hover,QMenu::item:selected,QListWidget::item:selected,QCalendarWidget QToolButton:hover{background:#34343a;color:white}
    QPushButton:focus,QLineEdit:focus,QComboBox:focus,QDoubleSpinBox:focus{border:1px solid #858590}
    QListWidget::item,QMenu::item,QCalendarWidget QToolButton{padding:6px}
    QCalendarWidget QWidget{background:#151518;color:#eeeeee}
    QCalendarWidget QAbstractItemView{selection-background-color:#eee;selection-color:#111}
    QToolTip{background:#17171a;color:white;border:1px solid #444;padding:5px}""")
def label(s,size=14,color='#dddde2',weight=400):
    w=QLabel(s)
    title=color=='black' and size>=20
    if title and size!=27 and not any('\u0600'<=c<='\u06ff' for c in s):s='✧  '+s
    w.setText(s)
    c={'black':'#fafafa','#555555':'#b2b2bc','#606060':'#b2b2bc'}.get(color,color)
    serif=title or size in (39,17,16)
    if title:size+=3
    if size==39:size=46
    font='Georgia' if serif else 'Segoe UI'
    style='italic' if size in (17,16,30) else 'normal'
    w.setStyleSheet(f"background:transparent;color:{c};font-family:'{font}';font-style:{style};font-size:{size}px;font-weight:{400 if serif else weight}")
    return w
class Sky(QWidget):
    def __init__(self):
        super().__init__()
        self.phase=0;self.mode=2
        self.timer=QTimer(self);self.timer.timeout.connect(self.twinkle)
        rng=random.Random(83)
        self.stars=[(rng.random(),rng.random(),rng.uniform(.35,1.2),rng.random()*6.28) for _ in range(280)]
    def showEvent(self,e):self.timer.start(65)
    def hideEvent(self,e):self.timer.stop()
    def twinkle(self):
        self.phase+=.055;self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height()
        clip=QPainterPath();clip.addRoundedRect(1,1,w-2,h-2,20,20);p.setClipPath(clip)
        mode=self.mode
        sky=QLinearGradient(0,0,0,h)
        colors=[('#3888ba','#92d9ec','#ffe2a1'),('#643869','#ef786b','#ffce81'),('#101532','#33347a','#967dbd')][mode]
        for t,c in zip((0,.6,1),colors):sky.setColorAt(t,QColor(c))
        p.fillPath(clip,sky);p.setPen(Qt.NoPen)
        if mode==2:
            for x,y,r,t in self.stars:
                v=.65+.35*math.sin(t+self.phase)
                p.setBrush(QColor(250,250,255,int(220*v)));p.drawEllipse(QPointF(x*w,y*h),r,r)
        p.translate(w-195,h)
        p.save();p.translate(0,4*math.sin(self.phase*.55))
        if mode==2:
            for x,y,r in [(-205,-95,6),(-130,-156,4),(-68,-106,7),(67,-123,5),(122,-158,7),(131,-65,4),(-174,-47,4),(-12,-174,3)]:
                r*=.9+.24*math.sin(self.phase+x)
                path=QPainterPath(QPointF(x,y-r*1.5))
                for a,b in [(r,0),(0,r*1.5),(-r,0),(0,-r*1.5)]:path.quadTo(x,y,x+a,y+b)
                p.fillPath(path,QColor('#ffffff'))
            moon=QPainterPath();moon.addEllipse(QPointF(14,-137),23,23)
            cut=QPainterPath();cut.addEllipse(QPointF(23,-145),22,22)
            halo=QRadialGradient(14,-137,59);halo.setColorAt(0,QColor(255,255,255,55));halo.setColorAt(1,QColor(255,255,255,0))
            p.fillRect(-46,-197,120,120,halo);p.fillPath(moon-cut,QColor('white'))
        else:
            x,y=(-143,-135) if mode==0 else (-153,-82)
            halo=QRadialGradient(x,y,105);halo.setColorAt(0,QColor(255,235,148,200));halo.setColorAt(1,QColor(255,205,120,0))
            p.fillRect(x-106,y-106,212,212,halo)
            p.setBrush(QColor('#fff5ce'));p.drawEllipse(QPointF(x,y),32,32)
            for i in range(8):
                bx=-320+i*71+22*math.sin(self.phase*.27+i);by=-159+(i*73)%95
                p.setBrush(QColor(255,248,237,54));p.drawEllipse(QPointF(bx,by),37+i*3,2+i%4)
            p.setPen(QPen(QColor('#332c46'),1.7));p.setBrush(Qt.NoBrush)
            for i in range(5):
                bx=-31+i*34+15*math.sin(self.phase*.4);by=-160+i*23%47
                k=5+2*math.sin(self.phase*3+i)
                bird=QPainterPath(QPointF(bx-8,by-k));bird.quadTo(bx-2,by-k,bx,by);bird.quadTo(bx+2,by-k,bx+8,by-k);p.drawPath(bird)
            p.setPen(Qt.NoPen)
        p.restore()
        for i in range(3):
            ridge=QPainterPath(QPointF(-w,0))
            for x in range(-w,230,4):ridge.lineTo(x,-66+i*19+12*math.sin(x*.025+i*4)+6*math.sin(.064*x+i))
            ridge.lineTo(230,0);p.fillPath(ridge,QColor(30,29,66,67+i*43))
        p.resetTransform()
        fade=QLinearGradient(0,0,w,0)
        for t,a in [(0,255),(.32,248),(.67,0)]:
            c=QColor(['#0b3449','#421f37','#141431'][mode]);c.setAlpha(a);fade.setColorAt(t,c)
        p.fillPath(clip,fade);p.translate(w-195,h)
        for i in range(18):
            x=i*23-223;y=-12-i*31%23
            p.fillRect(x,y,24,50,QColor('#242039'))
            p.setBrush(QColor('#242039'));p.drawEllipse(QPointF(x+12,y),11,10)
        for x,H in [(-122,80),(123,92),(-84,129),(86,149)]:
            c=QColor('#111028');p.fillRect(x-5,-H,10,H,c)
            roof=QPainterPath(QPointF(x-6,-H));roof.lineTo(x,-H-21);roof.lineTo(x+6,-H);p.fillPath(roof,c)
            for dy in (12,34):
                p.fillRect(x-9,dy-H,18,4,c);p.fillRect(x-1,dy-H-8,2,6,QColor('#dfdfe6'))
        for x,r,ht in [(0,57,36),(-64,32,20),(64,32,20)]:
            path=QPainterPath(QPointF(x-r,0));path.lineTo(x-r,-ht)
            path.cubicTo(x-r*1.15,-ht-r*.6,x-9,-ht-r*.67,x,-ht-r)
            path.cubicTo(x+9,-ht-r*.67,x+r*1.15,-ht-r*.6,x+r,-ht);path.lineTo(x+r,0)
            p.fillPath(path,QColor('#111028'));p.fillRect(x-1,-ht-r-11,2,12,QColor('#111028'))
        for x in range(-90,91,15):
            p.setBrush(QColor('#ffe1a6'));p.drawRoundedRect(x-2,-15,4,19,2,2)
        p.resetTransform();p.setBrush(Qt.NoBrush);p.setPen(QPen(QColor('#38383e'),1));p.drawPath(clip);p.end()

