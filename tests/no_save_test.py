"""Regression: use real browser localStorage and reload, for both entry points."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, os
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    context=browser.new_context()
    page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    # Seed legacy saves via a separate URL on the same origin (not an entry point).
    page.goto(base+'questions.json')
    page.evaluate('''() => {localStorage.setItem('nuestra-historia-intro-3d-v5','done');localStorage.setItem('nuestra-historia-save-final',JSON.stringify({version:1,p:{character:'chico',boss:5,elapsed:20,lives:4}}));localStorage.setItem('unrelated','preserve');}''')
    for path in ['index.html','Nuestra-historia.html']:
        page.goto(base+path)
        page.wait_for_function('window.HistoryIntro?.active === true')
        assert page.locator('#introLayer').is_visible()
        assert page.evaluate('HistoryIntro.seen()') is False
        assert page.evaluate("localStorage.getItem('nuestra-historia-intro-3d-v5')===null && localStorage.getItem('nuestra-historia-save-final')===null && localStorage.getItem('unrelated')==='preserve'")
        # Skip is the real finish() path; full 3D rendering is not needed for this regression.
        page.click('#introSkip');assert page.locator('#start').is_visible();assert page.locator('#resume').count()==0
        page.click('#start');page.click('#chico');page.click('#go');page.wait_for_timeout(1200)
        assert page.locator('#hud').is_visible()
        assert page.evaluate("localStorage.getItem('nuestra-historia-save-final')===null && localStorage.getItem('nuestra-historia-intro-3d-v5')===null")
        page.reload();page.wait_for_function('HistoryIntro.active === true');assert page.locator('#introLayer').is_visible()
        page.close();page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)));page.goto(base+path);page.wait_for_function('HistoryIntro.active === true');assert page.locator('#introLayer').is_visible()
        print('PASS: '+path+' legacy ignored, no resume, reload, close/reopen, no persisted progress',flush=True)
    assert not errors,errors
    browser.close()
server.shutdown()
