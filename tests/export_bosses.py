from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import base64,io
root=Path(__file__).resolve().parents[1];out=root/'assets'/'bosses';out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);p=b.new_page();p.set_content('<html><body></body></html>');p.add_script_tag(content=(root/'src/nightmares.js').read_text());data=p.evaluate('NightmareArt.atlas.map(fr=>{let c=document.createElement("canvas");c.width=260*12;c.height=212;let x=c.getContext("2d");fr.forEach((f,i)=>x.drawImage(f,i*260,0));return c.toDataURL();})');b.close()
for i,v in enumerate(data): (out/f'boss-{i+1:02}.png').write_bytes(base64.b64decode(v.split(',')[1]))
preview=Image.new('RGB',(1040,480),'#221b2e');d=ImageDraw.Draw(preview)
for i in range(8):
 f=Image.open(out/f'boss-{i+1:02}.png').crop((0,0,260,212));x=i%4*260;y=i//4*240;preview.paste(f,(x,y),f);d.text((x+10,y+216),f'{i+1} / 8',fill='#f8c3b0')
preview.save(root/'capturas'/'ocho-jefes.png');print('8 atlases, 12 frames each')
