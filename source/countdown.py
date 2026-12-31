from PySide6.QtCore import Qt,QRectF,QVariantAnimation,QEasingCurve
from PySide6.QtGui import QColor,QFont,QPainter,QPen,QLinearGradient
from PySide6.QtWidgets import QWidget,QHBoxLayout,QLabel
class Unit(QWidget):
    def __init__(self,caption):
        super().__init__()
        self.caption=caption
        self.setFixedSize(78,70)
        self.old=self.value='--'
        self.anim=QVariantAnimation(self);self.anim.setStartValue(0.);self.anim.setEndValue(1.)
        self.anim.setDuration(235);self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(lambda _:self.update())
    def change(self,n,animate=True):
        v=f'{n:02d}'
        if self.value==v:return
        self.anim.stop()
        self.old,self.value=self.value,v
        self.setAccessibleName(v+' '+self.caption)
        if self.old!='--' and self.isVisible() and animate:self.anim.start()
        self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        g=QLinearGradient(0,0,0,70)
        g.setColorAt(0,QColor(255,255,255,39));g.setColorAt(1,QColor(255,255,255,13))
        p.setPen(QPen(QColor(255,255,255,55),1));p.setBrush(g)
        p.drawRoundedRect(QRectF(.5,.5,77,69),14,14)
        font=QFont('Segoe UI');font.setPixelSize(12);font.setWeight(QFont.Medium)
        p.setFont(font);p.setPen(QColor('#e0e4f4'));p.drawText(QRectF(0,43,78,20),Qt.AlignCenter,self.caption)
        p.setClipRect(QRectF(0,3,78,41));font.setPixelSize(32);font.setWeight(QFont.DemiBold);p.setFont(font)
        p.setPen(Qt.white)
        t=self.anim.currentValue() if self.anim.state()==QVariantAnimation.Running else 1.
        for i in (0,1):
            x=20+i*19
            if self.old[i]!=self.value[i] and t<1:
                p.setOpacity(1-t);p.drawText(QRectF(x,2-27*t,19,42),Qt.AlignCenter,self.old[i])
                p.setOpacity(t);y=2+28*(1-t)
            else:y=2
            p.drawText(QRectF(x,y,19,42),Qt.AlignCenter,self.value[i]);p.setOpacity(1)
        p.end()
class Countdown(QWidget):
    def __init__(self,ar):
        super().__init__();self.setLayoutDirection(Qt.LeftToRight);self.setFixedSize(276,70)
        self.setStyleSheet('background:transparent')
        l=QHBoxLayout(self);l.setContentsMargins(0,0,0,0);l.setSpacing(4)
        self.units=[]
        for name in (['ساعة','دقيقة','ثانية'] if ar else ['Hours','Minutes','Seconds']):
            if self.units:
                colon=QLabel(':');colon.setAlignment(Qt.AlignCenter);colon.setStyleSheet('font:600 22px "Segoe UI"; color:#cbd1ea;padding-bottom:16px');l.addWidget(colon)
            unit=Unit(name);self.units.append(unit);l.addWidget(unit)
        self.last=None
    def showTime(self,total):
        h,r=divmod(max(0,total),3600);m,s=divmod(r,60)
        for u,n in zip(self.units,(h,m,s)):u.change(n,self.last is not None and self.last-total==1)
        self.last=total
        self.setAccessibleName(f'{h:02}:{m:02}:{s:02}')

