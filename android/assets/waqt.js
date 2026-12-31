'use strict'
const $=id=>document.getElementById(id), all=s=>Array.from(document.querySelectorAll(s))
const load=name=>fetch(name+'.json').then(r=>r.json())
const names=['Fajr','Dhuhr','Asr','Maghrib','Isha'],arabic=['الفجر','الظهر','العصر','المغرب','العشاء']
let cfg=JSON.parse(Waqt.settings()),fresh=!cfg.zone,ar=!!cfg.ar,page='',data={},cities,book,verses,chapter=0,chosen,available=[],loading=false
if(fresh)cfg={city:'Makkah',lat:21.3891,lon:39.8579,zone:'Asia/Riyadh',ar:navigator.language.startsWith('ar'),notify:false,sound:false,online:false,qibla:false}
ar=cfg.ar
const t=(a,b)=>ar?b:a
let monthStart
function lunarDate(day){
    const n=Date.parse(day)/86400000
    if(n<monthStart[0]||n>=monthStart[monthStart.length-1]+30)return '—'
    let i=monthStart.findIndex(x=>x>n)-1
    if(i<0)i=monthStart.length-1
    const m=t("Muharram|Safar|Rabi I|Rabi II|Jumada I|Jumada II|Rajab|Sha'ban|Ramadan|Shawwal|Dhul Qa'dah|Dhul Hijjah","محرم|صفر|ربيع الأول|ربيع الآخر|جمادى الأولى|جمادى الآخرة|رجب|شعبان|رمضان|شوال|ذو القعدة|ذو الحجة").split('|')
    return (n-monthStart[i]+1)+' '+m[i%12]+' '+(1343+Math.floor(i/12))+t(' AH',' هـ')
}
function language(){
    document.documentElement.lang=t('en','ar')
    document.documentElement.dir=t('ltr','rtl')
    all('[data-t]').forEach(el=>el.textContent=el.dataset.t.split('|')[+ar])
    $('heading').textContent=fresh?t('Welcome to Waqt','مرحبًا بك في وقت'):t('Settings','الإعدادات')
    $('place').textContent=cfg.city.split(',')[0]
    $('lat').placeholder=t('Latitude','خط العرض');$('lon').placeholder=t('Longitude','خط الطول')
    $('city').disabled=fresh
    document.querySelector('nav').hidden=fresh
    $('notify').onchange=()=>$('sound').disabled=!$('notify').checked
}
function show(p){
    if(fresh)p='settings'
    if(page==='quran'&&p!=='quran')$('audio').pause()
    page=p;all('main').forEach(m=>m.hidden=m.id!==p)
    all('nav button').forEach(b=>b.classList.toggle('on',b.dataset.page===p))
    if(p==='settings'){
        ar=cfg.ar;language()
        $('language').value=t('en','ar')
        choose([cfg.city,cfg.lat,cfg.lon,cfg.zone]);$('search').value=''
        for(const id of ['notify','sound','qibla','online'])$(id).checked=cfg[id]
        $('notify').onchange()
    }else{ar=cfg.ar;language();redraw()}
    if(p==='calendar')calendar()
    if(p==='quran')selectChapter(chapter,false)
    window.scrollTo(0,0);permissionState()
}
function back(){if(page==='home'||fresh)Waqt.minimize();else show('home')}
function resumeApp(){if(!fresh){redraw();permissionState()}}
function permissionState(){
    const notify=cfg.notify&&!Waqt.allowed(),sound=cfg.notify&&cfg.sound&&!Waqt.exact()
    $('permission').hidden=!(notify||sound)||page!=='home'
    $('permissionText').textContent=notify?t('Allow notifications for prayer reminders.','اسمح بالإشعارات لتلقي التنبيهات.'):t('Allow alarms for timed Adhan audio. Until then, reminders are silent.','اسمح بالمنبهات لتشغيل الأذان في وقته.')
}
$('manage').onclick=()=>Waqt.manage()
function choose(c){
    chosen=c;$('chosen').textContent=c[0];$('lat').value=c[1];$('lon').value=c[2];$('zone').value=c[3]
    $('results').replaceChildren()
}
function norm(s){return s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f\u064b-\u065f\u0670]/g,'').replace(/ٱ/g,'ا').replace(/[٠-٩]/g,n=>'٠١٢٣٤٥٦٧٨٩'.indexOf(n)).replace(/[-' ]/g,'')}
$('search').oninput=()=>{
    let q=norm($('search').value)
    $('results').replaceChildren()
    if(!q)return
    for(let i=0;i<cities.length;i++){
        if(!available[i].includes(q))continue
        let el=document.createElement('button')
        el.textContent=cities[i][0];el.onclick=()=>{choose(cities[i]);$('search').value=''}
        $('results').append(el)
        if($('results').children.length>=30)break
    }
}
$('language').onchange=()=>{ar=$('language').value==='ar';language()}
$('save').onclick=()=>{
    let lat=$('lat').valueAsNumber,lon=$('lon').valueAsNumber,zone=$('zone').value
    try{
        if(!isFinite(lat)||!isFinite(lon)||Math.abs(lat)>90||Math.abs(lon)>180||!zone)throw Error()
        new Intl.DateTimeFormat('en',{timeZone:zone})
    }catch(e){$('error').textContent=t('Check coordinates and time zone.','تحقق من الإحداثيات والمنطقة الزمنية.');return}
    const city=lat===chosen[1]&&lon===chosen[2]&&zone===chosen[3]?chosen[0]:t('Custom location','موقع مخصص')
    cfg={ar,city,lat,lon,zone}
    for(const id of ['notify','sound','qibla','online'])cfg[id]=$(id).checked
    cfg.sound=cfg.notify&&cfg.sound
    Waqt.save(JSON.stringify(cfg));fresh=false;$('error').textContent=''
    show('home');if(cfg.online)Waqt.refresh()
}
function fmt(ms,opts,locale=t('en-GB','ar-EG')){return new Intl.DateTimeFormat(locale,{timeZone:cfg.zone,...opts}).format(ms)}
function clock(ms){return fmt(ms,{hour:'2-digit',minute:'2-digit',hour12:!ar},t('en-US','ar-EG'))}
const pad=n=>String(n).padStart(2,'0')
function tick(){
    if(page!=='home'||!data.days)return
    const now=Date.now()
    if(fmt(now,{year:'numeric',month:'2-digit',day:'2-digit'},'sv-SE')!==data.date){redraw();if(cfg.online)Waqt.refresh();return}
    const today=data.days[1],next=today.findIndex(x=>x>now),idx=next<0?0:next
    const remaining= Math.max(0,Math.ceil(((next<0?data.days[2][0]:today[idx])-now)/1000))
    $('now').textContent=fmt(now,{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false})
    $('next').textContent=(ar?arabic:names)[idx];$('at').textContent=clock(next<0?data.days[2][0]:today[idx])
    $('until').textContent=(next<0?t('Tomorrow · ','غدًا · '):'')+t('Starts in','الوقت المتبقي')
    all('.timer b').forEach((el,i)=>{
        let n=pad([Math.floor(remaining/3600),Math.floor(remaining/60)%60,remaining%60][i])
        if(el.textContent!==n){el.textContent=n;if(el.animate&&!matchMedia('(prefers-reduced-motion:reduce)').matches)el.animate([{transform:'translateY(-6px)',opacity:.3},{transform:'translateY(0)',opacity:1}],190)}
    })
    document.body.className=now<today[0]||now>=today[4]?'night':now<today[2]?'day':'eve'
    all('#prayers .line').forEach((el,i)=>el.classList.toggle('active',i===next))
    const start=now<today[0]?data.days[0][3]:today[3],end=now<today[0]?today[0]:data.days[2][0]
    $('midnight').textContent=clock((start+end)/2);$('third').textContent=clock(start+2*(end-start)/3)+' – '+clock(end)
}
function redraw(){
    if(fresh||!book)return
    data=JSON.parse(Waqt.times())
    if(!data.days){$('prayers').textContent=t('Times unavailable for this location.','المواقيت غير متاحة لهذا الموقع.');$('next').textContent='—';$('at').textContent='';all('.timer b,#third,#midnight').forEach(el=>el.textContent='—');return}
    const opts={day:'numeric',month:'long',year:'numeric'}
    $('day').textContent=fmt(Date.now(),{...opts,weekday:'long'})
    $('lunar').textContent=lunarDate(data.date)
    $('prayers').replaceChildren()
    data.days[1].forEach((ms,i)=>{
        const row=document.createElement('div');row.className='line'
        const name=document.createElement('span'),v=document.createElement('b')
        name.className='name';name.textContent=(ar?arabic:names)[i];v.textContent=clock(ms)
        row.append(name,v);$('prayers').append(row)
    })
    $('direction').hidden=!cfg.qibla;$('angle').textContent=data.qibla.toFixed(1)+'°'
    const [ref,meaning]=verses[(Date.parse(data.date)/86400000+719163)%verses.length]
    const [s,a]=ref.split(':').map(Number)
    $('verse').textContent=book[s-1][2][a-1].replace(book[0][2][0]+' ','')
    $('meaning').textContent=ar?'':meaning;$('ref').textContent=t('Quran ','القرآن الكريم ')+ref
    if(page==='home'&&fmt(Date.now(),{year:'numeric',month:'2-digit',day:'2-digit'},'sv-SE')===data.date)tick()
}
function calendar(){
    $('pick').value=data.date||new Date().toISOString().slice(0,10)
    $('pick').onchange=()=>{
        const dt=new Date($('pick').value+'T12:00:00Z')
        if(isNaN(dt))return
        $('hijri').textContent=lunarDate($('pick').value)
        const month=$('month'),y=dt.getUTCFullYear(),m=dt.getUTCMonth()
        month.replaceChildren()
        for(const n of (ar?'ح ن ث ر خ ج س':'Su Mo Tu We Th Fr Sa').split(' ')){const h=document.createElement('small');h.textContent=n;month.append(h)}
        for(let j=0;j<new Date(Date.UTC(y,m,1)).getUTCDay();j++)month.append(document.createElement('i'))
        for(let j=1;j<=new Date(Date.UTC(y,m+1,0)).getUTCDate();j++){
            let b=document.createElement('button');b.textContent=j;b.classList.toggle('picked',j===dt.getUTCDate())
            b.onclick=()=>{$('pick').value=y+'-'+pad(m+1)+'-'+pad(j);$('pick').onchange()};month.append(b)
        }
    }
    $('pick').onchange()
}
$('today').onclick=calendar
const audio=$('audio')
function filter(){
    $('chapters').replaceChildren()
    const q=norm($('query').value)
    book.forEach(([a,e],i)=>{
        if(q&&q!==String(i+1)&&!norm(a+e).includes(q))return
        $('chapters').add(new Option((i+1)+' · '+a+' · '+e,i))
    })
    if(q&&$('chapters').options.length)selectChapter(Number($('chapters').value),false)
    else $('chapters').value=chapter
}
function selectChapter(i,play){
    if(i<0||i>=114)return
    if(chapter!==i){audio.pause();audio.removeAttribute('src');audio.load()}
    chapter=i;$('chapters').value=i
    const [a,e,lines]=book[i]
    $('title').textContent=a+' · '+e
    $('scripture').textContent=lines.map((s,k)=>s+' ﴿'+(k+1).toLocaleString('ar-EG')+'﴾').join(' ')
    $('streamStatus').textContent=''
    if(play)start()
}
function start(){
    if(!audio.getAttribute('src')||audio.error)audio.src='https://cdn.mp3quran.net/audio/mishary-alafasy/r1/'+String(chapter+1).padStart(3,'0')+'.mp3'
    audio.play().catch(()=>{$('streamStatus').textContent=t('Check your internet and try again.','تحقق من اتصال الإنترنت.')})
}
function change(delta){$('query').value='';filter();selectChapter(chapter+delta,true);scrollTo(0,0)}
$('play').onclick=()=>audio.paused?start():audio.pause()
audio.onplaying=()=>{$('play').textContent=t('Pause','إيقاف مؤقت');$('streamStatus').textContent='MP3Quran'}
audio.onpause=()=>$('play').textContent=t('Play','تشغيل')
audio.onended=()=>{if($('continuous').checked&&chapter<113)change(1)}
$('query').oninput=filter;$('chapters').onchange=()=>selectChapter(Number($('chapters').value),false)
$('prev').onclick=()=>change(-1);$('skip').onclick=()=>change(1)
Promise.all(['cities','quran','verses','hijri'].map(load)).then(values=>{
    [cities,book,verses,monthStart]=values
    available=cities.map(c=>norm(c[0]))
    Array.from(new Set(cities.map(c=>c[3]).concat(cfg.zone))).sort().forEach(z=>$('zone').add(new Option(z,z)))
    filter();all('nav button').forEach(b=>b.onclick=()=>show(b.dataset.page));$('city').onclick=()=>{show('settings');$('search').focus()}
    for(let i=1;i<65;i++){
        const s=document.createElementNS('http://www.w3.org/2000/svg','circle')
        s.setAttribute('cx',(i*59)%390);s.setAttribute('cy',i*i%164);s.setAttribute('r',i%7===0?1.4:.6);s.setAttribute('fill','#eeeaff');$('stars').append(s)
    }
    show(fresh?'settings':'home')
    if(cfg.online)Waqt.refresh()
    setInterval(tick,1000);setInterval(()=>{if(cfg.online)Waqt.refresh()},3600000)
})

