import waqt as w
from unittest.mock import patch
loc=['Amsterdam',52.37,4.9,'Europe/Amsterdam']
d=w.date(2026,12,31)
assert 125<w.bearing(*loc[1:3])<126
class Fake:
    serial=0
    class status:
        def setText(s):pass
    class received:
        def emit(token,times,src):results.append(src)
    def __init__(self):self.loc,self.d=loc,d
class Immediate:
    def __init__(self,target,daemon):self.start=target
obj=Fake()
results=[]
original=w.schedule
def mock(loc,d,i):
    if i in down:raise TimeoutError
    return original(loc,d,0)
with patch.object(w.threading,'Thread',Immediate),patch.object(w,'schedule',mock):
    for down in [{1},{1,2},set(range(1,11)),set()]:w.Window.refresh(obj)
assert results==[2,3,0,1]
print('Failover and recovery passed',results)
for city in [loc,['Tokyo',35.68,139.69,'Asia/Tokyo'],['NY',40.7,-74,'America/New_York'],['Colombo',6.93,79.86,'Asia/Colombo']]:
    for month in range(1,13):original(city,d.replace(month=month,day=15),0)
print('48 offline checks passed')


