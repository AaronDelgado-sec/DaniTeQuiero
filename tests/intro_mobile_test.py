from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parents[1]
html=(r/'Nuestra-historia.html').read_text()
def load(p,store={}):
 mock='<script>const store='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v),removeItem:k=>delete store[k]}});</script>'
 p.set_content(html.replace('<head>','<head>'+mock,1))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);errs=[];p.on('pageerror',lambda e:errs.append(str(e)));load(p);p.wait_for_function('window.HistoryIntro && HistoryIntro.phase === "ready"');p.tap('#introPlay');p.evaluate('HistoryIntro.testAdvance(155)');assert p.evaluate('HistoryIntro.phase')=='chat';p.evaluate('HistoryIntro.testAdvance(500)');p.wait_for_timeout(350);p.screenshot(path=str(r/'capturas/intro-mobile.png'));p.tap('#chatOriginals');assert p.locator('#galleryImages img').count()==3;p.tap('#galleryClose');p.evaluate('HistoryIntro.testAdvance(2200)');p.tap('#chatExit');p.evaluate('HistoryIntro.testAdvance(450)');assert p.evaluate('HistoryIntro.phase')=='done';p.tap('#config');p.tap('#replayIntro');p.wait_for_function('HistoryIntro.phase === "ready"');p.tap('#introSkip');assert p.locator('#start').is_visible();saved=p.evaluate('({...store})');p.close();p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);p.on('pageerror',lambda e:errs.append(str(e)));load(p,saved);p.wait_for_function('window.HistoryIntro && document.querySelector("#start")');assert not p.evaluate('HistoryIntro.active');assert not errs,errs;print('PASS: móvil emulado, galería, salida, replay y persistencia de intro');b.close()
