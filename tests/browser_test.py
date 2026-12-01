from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
import json
html=(root/'Nuestra-historia.html').read_text().replace("new URLSearchParams(location.search).has('test')",'true')
def load(page, saved=None):
 mock='<script>const store = '+json.dumps(saved or {})+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v),removeItem:k=>delete store[k]}});</script>'
 page.set_content(html.replace('<head>','<head>'+mock,1));page.wait_for_function('window.__game')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--allow-file-access-from-files'])
 page=browser.new_page(viewport={'width':1200,'height':800});errors=[];page.on('pageerror',lambda e: errors.append(str(e)));load(page);page.screenshot(path=str(root/'capturas'/'nuestra-menu.png'));page.click('#start');page.click('#chico');page.click('#go');page.wait_for_function('__game.state === "RUNNING"');page.keyboard.down('ShiftLeft');assert page.evaluate('__game.player.duck');page.keyboard.down('ShiftRight');page.keyboard.up('ShiftLeft');assert page.evaluate('__game.player.duck');page.keyboard.up('ShiftRight');assert not page.evaluate('__game.player.duck');page.keyboard.down('ArrowDown');assert not page.evaluate('__game.player.duck');page.keyboard.up('ArrowDown');page.keyboard.press('Space');assert page.evaluate('__game.player.jumps')==1;page.keyboard.press('Space');assert page.evaluate('__game.player.jumps')==2;page.keyboard.press('Escape');assert page.evaluate('__game.state')=='PAUSED';elapsed=page.evaluate('__game.progress.elapsed');page.evaluate('__game.step(120)');assert page.evaluate('__game.progress.elapsed')==elapsed;page.click('#unpause');page.evaluate('__game.clearObstacles()');page.screenshot(path=str(root/'capturas'/'nuestra-run.png'));
 # Simulate collisions and retry. Advance the game's own fixed-timestep update, not wall time.
 for _ in range(10):page.evaluate('__game.step(120);__game.setObstacle();__game.step(1)')
 assert page.evaluate('__game.state')=='GAME_OVER',page.evaluate('__game.progress');page.click('#retry');assert page.evaluate('__game.progress.lives')==10;
 for i,a in enumerate(['A','A','A','A','A','B','A','B']):
  page.evaluate('__game.clearObstacles();__game.step(Math.ceil((40-__game.progress.elapsed)*60)+125)');page.wait_for_function('__game.state === "QUESTION"');assert page.evaluate('__game.progress.total')==(i+1)*40
  page.screenshot(path=str(root/'capturas'/f'boss-{i+1}.png'));
  if i==0:page.screenshot(path=str(root/'capturas'/'nuestra-question.png'));page.click('#choiceB');assert page.evaluate('__game.state')=='QUESTION';assert page.locator('#feedback').inner_text();
  assert page.locator('.answer-choice').count()==(2 if i==6 else 3);page.click('#choice'+a);assert page.evaluate('__game.state')=='BOSS_DEFEATED';page.evaluate('__game.step(265)');assert page.evaluate('__game.progress.boss')==i+1
  if i==2: # no persistent checkpoint; the current session retains its progress
   assert page.evaluate('__game.progress.boss')==3;assert page.evaluate("localStorage.getItem('nuestra-historia-save-final')===null")
 page.evaluate('__game.step(800)');assert page.evaluate('__game.state')=='COMPLETED';assert page.evaluate('__game.progress.total')==320;page.screenshot(path=str(root/'capturas'/'nuestra-final.png'));assert not errors,errors
 print('PASS Chromium: selección chico, doble salto, pausa, diez colisiones, recuperación, 8 jefes, respuesta incorrecta, checkpoint temporal sin guardado, 320 s, final, consola sin errores')
 mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2);load(mobile);mobile.screenshot(path=str(root/'capturas'/'nuestra-mobile.png'));mobile.click('#start');mobile.click('#chica');mobile.click('#go');mobile.tap('#jump');assert mobile.evaluate('__game.player.jumps')==1;print('PASS Chromium móvil emulado: selección chica, salto táctil');
 setup=browser.new_page(viewport={'width':1200,'height':800},accept_downloads=True);load(setup);setup.click('#config');setup.click('#privateSettings');assert setup.locator('#a2').input_value()=='A';assert setup.locator('#a5').input_value()=='A';assert setup.locator('#a6').input_value()=='B';assert setup.locator('#a7').input_value()=='A';assert setup.locator('#a8').input_value()=='B';
 setup.evaluate('window.URL.createObjectURL = blob => {window.exportedBlob=blob;return "blob:test"}; HTMLAnchorElement.prototype.click=function(){}');setup.click('#exportGame');exported=setup.evaluate('exportedBlob.text()');assert 'window.EMBEDDED_PERSONALIZED=true' in exported;import re;eq=json.loads(re.search(r'window\.EMBEDDED_QUESTIONS=(.*?);window\.EMBEDDED_PERSONALIZED',exported).group(1));assert eq==json.loads((root/'questions.json').read_text());setup.click('#saveConfig');assert setup.evaluate('__game.questions.every(q=>Core.configured(q))');print('PASS configuración privada y generación de HTML personalizado con respuestas incorporadas');browser.close()
