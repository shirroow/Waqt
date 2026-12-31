from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
import math,random
from pathlib import Path
root=Path(__file__).parent
def star(p,x,y,r,c):
    path=QPainterPath(QPointF(x,y-r))
    for a,b in [(r*.81,0),(0,r),(-r*.81,0),(0,-r)]:path.quadTo(x,y,x+a,y+b)
    p.fillPath(path,QColor(c))
def logo(p,x,y,size,back=True):
    p.save();p.translate(x,y);p.scale(size/100,size/100);p.setPen(Qt.NoPen)
    if back:
        g=QLinearGradient(0,0,85,100);g.setColorAt(0,QColor('#8297ff'));g.setColorAt(.58,QColor('#4237a1'));g.setColorAt(1,QColor('#1e1747'))
        p.setBrush(g);p.drawRoundedRect(QRectF(1,1,98,98),26,26)
    q=QPainterPath();q.addEllipse(QPointF(48,51),35,35)
    hole=QPainterPath();hole.addEllipse(QPointF(60,40),32,32)
    p.fillPath(q-hole,QColor('#fbf8ff'))
    star(p,69,27,15,'#ffe29f')
    dome=QPainterPath(QPointF(36,61));dome.cubicTo(32,49,47,46,51,38);dome.cubicTo(55,46,70,49,66,61);dome.quadTo(51,65,36,61);p.fillPath(dome,QColor('#fff3d5'))
    p.restore()
if __name__=='__main__':
    from PIL import Image
    app=QApplication([])
    canvas=QImage(1024,1024,QImage.Format_ARGB32);canvas.fill(Qt.transparent)
    p=QPainter(canvas);p.setRenderHint(QPainter.Antialiasing);logo(p,0,0,1024);p.end();canvas.save('logo.png')
    Image.open('logo.png').save('Waqt.ico',sizes=[(x,x) for x in [16,20,24,32,40,48,64,96,128,256]])
    quit()
class Intro(QWidget):
    def __init__(self,parent):
        super().__init__(parent);self.setGeometry(parent.rect());self.show();self.raise_()
        self.anim=QVariantAnimation(self);self.anim.setDuration(1750);self.anim.setStartValue(0.0);self.anim.setEndValue(1.0);self.t=0
        self.anim.valueChanged.connect(self.frame);self.anim.finished.connect(self.deleteLater);self.anim.start()
    def frame(self,t):self.t=t;self.setGeometry(self.parent().rect());self.update()
    def mousePressEvent(self,e):self.anim.stop();self.deleteLater()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.setOpacity(min(1,(1-self.t)*4));p.fillRect(self.rect(),QColor('#090a16'))
        p.translate(self.width()/2,self.height()/2)
        k=1-(1-min(1,self.t*2.3))**3
        for i in range(27):
            a=2.4*i;r=(100+i*7)*(.65+k*.35);star(p,r*math.cos(a),r*math.sin(a)*.75,2+i%5,'#8690c1')
        logo(p,-46+101*k,-46,92,False)
        p.setOpacity(p.opacity()*k);p.setPen(QColor('#fff9ee'));p.setFont(QFont('Georgia',47,QFont.Normal,True))
        p.setClipRect(QRectF(54-213*k,-70,213*k,140));p.drawText(QRectF(-154,-60,210,120),Qt.AlignCenter,'Waqt');p.end()
from language import tr
paths={
'Quran':'M12 6Q7 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20M6 9L9 10M15 10L18 9',
'Location':'M20 10C20 15 12 22 12 22S4 15 4 10A8 8 0 1 1 20 10ZM15 10A3 3 0 1 1 9 10A3 3 0 1 1 15 10',
'Calendar':'M5 5H19Q21 5 21 7V19Q21 21 19 21H5Q3 21 3 19V7Q3 5 5 5ZM7 3V7M17 3V7M3 10H21M8 14H9M14 14H15M8 17H9',
'Settings':'M3 6H8M12 6H21M3 12H14M18 12H21M3 18H6M10 18H21M12 6A2 2 0 1 1 8 6A2 2 0 1 1 12 6M18 12A2 2 0 1 1 14 12A2 2 0 1 1 18 12M10 18A2 2 0 1 1 6 18A2 2 0 1 1 10 18',
'Support':'M12 21L4 13C-2 6 6 0 12 7C18 0 26 6 20 13Z',
'Refresh':'M20 9A8.5 8.5 0 1 0 20 15M20 3V9H14',
'Credits':'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M12 11V17M12 7V7.3',
'Fajr':'M2 17H22M5 21H19M6 17A6 6 0 0 1 18 17M12 8V2M9 5L12 2L15 5M3 9L5 11M21 9L19 11',
'Dhuhr':'M17 12A5 5 0 1 1 7 12A5 5 0 1 1 17 12M12 2V4M12 20V22M2 12H4M20 12H22M5 5L6 6M18 18L19 19M5 19L6 18M18 6L19 5',
'Asr':'M4 15A8 8 0 1 1 20 15M2 16H22M6 20H18',
'Maghrib':'M2 17H22M5 21H19M6 17A6 6 0 0 1 18 17M12 8V2M9 5L12 8L15 5M3 9L5 11M21 9L19 11',
'Isha':'M20 15A9 9 0 0 1 9 3A9.5 9.5 0 1 0 20 15ZM17 3V9M14 6H20'}
from PySide6.QtSvg import QSvgRenderer
def icon(name,c):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="none" stroke="{c}" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="{paths[name]}"/></svg>'
    im=QPixmap(72,72);im.fill(Qt.transparent);p=QPainter(im);QSvgRenderer(svg.encode()).render(p);p.end();return QIcon(im)
class Tool(QPushButton):
    def __init__(self,name,fn):
        super().__init__();self.name=name;self.setAccessibleName(tr(name));self.setToolTip(tr(name));self.clicked.connect(fn)
        self.setCursor(Qt.PointingHandCursor);self.setFixedSize(47,36);self.setFlat(True)
        self.anim=QVariantAnimation(self);self.anim.setDuration(165);self.anim.setStartValue(0.);self.anim.setEndValue(1.);self.anim.valueChanged.connect(lambda _:self.update())
        self.setIcon(icon(name,'#edf0ff'))
    def enterEvent(self,e):self.anim.setDirection(QAbstractAnimation.Forward);self.anim.start()
    def leaveEvent(self,e):self.anim.setDirection(QAbstractAnimation.Backward);self.anim.start()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);k=self.anim.currentValue() or 0
        p.setPen(Qt.NoPen);p.setBrush(QColor(51,136,255,255 if self.isDown() or self.hasFocus() else int(245*k)))
        p.drawRoundedRect(self.rect(),18,18)
        size=21+int(k*3);self.icon().paint(p,(47-size)//2,(36-size)//2,size,size);p.end()
def toolbar(line,items):
    frame=QFrame();frame.setObjectName('dock');frame.setStyleSheet('#dock{background:#1b1e2a;border:1px solid #343747;border-radius:23px}')
    l=QHBoxLayout(frame);l.setContentsMargins(5,5,5,5);l.setSpacing(2)
    for name,fn in items:l.addWidget(Tool(name,fn))
    line.addWidget(frame)

