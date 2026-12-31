from urllib.request import Request,urlopen
from urllib.parse import urlencode
from datetime import datetime, time, timedelta,timezone
import json
providers=['Offline','Aladhan','IslamCave','SITP','PrayCalc','Niyyara','UmmahAPI','QuranGallery','GlianaLabs','Zikr e Quran','Azan Quran ET']
sites=['aladhan.com/prayer-times-api','islamcave.com','sitp.app/en/docs','praycalc.org/features/api','niyyara.com/widget/','ummahapi.com/prayer-times-api','qurangallery.com/prayer/developers','ai.glianalabs.com/id/api/jadwal-sholat','zikrequran.com/api-docs','azan.quran.et/']
def extra(src,a,b,z,d):
    args=dict(lat=a,lng=b,method='mwl',date=d)
    if src==4:
        args=dict(lat=a,lng=b,tz=z,method='MWL',to=d,**{'from':d})
        url='praycalc.com/api/prayers'
    if src==5:
        url='niyyara.com/api/prayer/times';args.update(tz=z,madhab='shafi',method='MWL')
    if src==6:
        url='ummahapi.com/api/prayer-times';args.update(method='MWL')
    if src==7:
        url='qurangallery.com/prayer/api/timetable';args.pop('date');args.update(days=1,asr='standard',**{'from':d})
    if src==8:url='api.glianalabs.com/v1/tools/prayer-times'
    if src==9:
        url='zikrequran.com/api/prayer-times';args.pop('date');args.update(method=3,month=d.month,year=d.year)
    if src==10:
        url='azan.quran.et/v1/prayer-times';args.update(method='MuslimWorldLeague',timezone=z)
    req=Request('https://'+url+'?'+urlencode(args),headers={'User-Agent':'Waqt/1.1 (Windows desktop prayer timetable)','Accept':'application/json'})
    with urlopen(req,timeout=5) as r:j=json.loads(r.read(500000))
    if src==4:j=j[0];data=j['prayers']
    if src==5:data=j['times']
    if src==6:j=j['data'];data=j['prayer_datetimes']
    if src==7:j=j['days'][0];data=j
    if src==8:
        tz=timezone(timedelta(hours=float(j['location']['utc_offset'])))
        data={k:datetime.combine(d,time.fromisoformat(v),tz).isoformat() for k,v in j['times'].items() if k in ['fajr','dhuhr','asr','maghrib','isha']}
    if src==9:
        month=j['data']
        if month['meta']['method']['id']!=3:raise ValueError()
        data=next(row['timings'] for row in month['days'] if row['gregorian']==d.strftime('%d-%m-%Y'))
    if src==10:
        j=j['data']
        if j['date']['gregorian']!=str(d):raise ValueError()
        return {k:j['times'][k]['utc'] for k in ('fajr','dhuhr','asr','maghrib','isha')}
    if src!=9 and j['date']!=str(d):raise ValueError('Date mismatch')
    return {k.lower():v for k,v in data.items()}


