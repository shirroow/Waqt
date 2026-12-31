from playwright.sync_api import sync_playwright
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    p=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errors=[]
    p.on('pageerror',lambda error:errors.append(str(error)))
    p.route('https://appassets.androidplatform.net/*',lambda r:r.fulfill(path=str(Path('assets')/r.request.url.split('/')[-1])))
    p.add_init_script("""window.Waqt={settings:()=>'{}',save:s=>{},allowed:()=>false,exact:()=>false,refresh:()=>{},times:()=>{
    let d=new Date(),date=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Riyadh',year:'numeric',month:'2-digit',day:'2-digit'}).format(d);
    let days=[-1,0,1].map(n=>[132,552,745,905,980].map(m=>Date.parse(date)+n*86400000+m*60000));
    return JSON.stringify({date,days,qibla:308.1})}}""")
    p.goto('https://appassets.androidplatform.net/index.html')
    p.wait_for_timeout(1500);print(errors)
    p.locator('#save').click(timeout=4000)
    p.wait_for_timeout(500)
    p.screenshot(path='build/phone.png')
    assert p.locator('#prayers .line').count()==5
    assert not p.locator('#direction').is_visible()
    p.locator('[data-page=quran]').click();assert p.locator('#chapters option').count()==114
    p.locator('#query').fill('114');assert p.locator('#chapters').input_value()=='113'
    p.locator('[data-page=calendar]').click();assert p.locator('#month button').count()>=28
    p.locator('[data-page=settings]').click();p.locator('#language').select_option('ar');p.locator('#qibla').check();p.locator('#save').click()
    assert p.locator('#direction').is_visible()
    p.screenshot(path='build/rtl.png')
    print('Mobile layout, optional Qibla, 114 chapters, search, calendar, Arabic passed',errors);assert not errors
    b.close()
