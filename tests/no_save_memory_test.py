"""Fallback for sandboxes that block navigation: run actual bundled scripts in Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re
root=Path(__file__).resolve().parents[1]
html=(root/'Nuestra-historia.html').read_text()
# Canvas drawing is blocked by this sandbox; stub only visual sprite/draw routines.
html=re.sub(r'^function sprite\(.*$', 'function sprite(){}',html,flags=re.M)
a=html.index('function draw(){'); b=html.index('function loop(now)',a);html=html[:a]+'function draw(){}\n'+html[b:]
seed={'nuestra-historia-intro-3d-v5':'done','nuestra-historia-save-final':json.dumps({'version':1,'p':{'character':'chico','boss':5,'elapsed':20,'lives':4}}),'unrelated':'preserve'}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    errors=[]
    for i in range(3):
        page=browser.new_page(viewport={'width':1200,'height':800});page.on('pageerror',lambda e: errors.append(str(e)))
        mock='''<script>const store=SEED;Object.defineProperty(store,'getItem',{value:k=>store[k]??null});Object.defineProperty(store,'setItem',{value:(k,v)=>store[k]=String(v)});Object.defineProperty(store,'removeItem',{value:k=>delete store[k]});Object.defineProperty(window,'localStorage',{value:store});</script>'''.replace('SEED',json.dumps(seed))
        page.set_content(html.replace('<head>','<head>'+mock,1));page.wait_for_function('window.HistoryIntro?.active === true');assert page.locator('#introLayer').is_visible();assert not page.evaluate('HistoryIntro.seen()');assert page.evaluate("!Object.keys(store).some(k=>/^nuestra-historia-(save|intro)/.test(k)) && store.unrelated==='preserve'")
        page.click('#introSkip');assert page.locator('#start').is_visible();assert page.locator('#resume').count()==0
        page.click('#start');page.click('#chico');page.click('#go');page.wait_for_function("!document.getElementById('hud').hidden",timeout=5000);page.wait_for_timeout(5500 if i==0 else 100)
        assert page.evaluate("!Object.keys(store).some(k=>/^nuestra-historia-(save|intro)/.test(k))")
        page.evaluate("window.dispatchEvent(new Event('pagehide'))");assert page.evaluate("!Object.keys(store).some(k=>/^nuestra-historia-(save|intro)/.test(k))")
        seed=page.evaluate('({...store})');page.close()
    assert not errors,errors
    print('PASS: 3 fresh documents, legacy saves removed, intro active every time, no resume, no persistence after gameplay/5s/pagehide; unrelated key retained')
    browser.close()
