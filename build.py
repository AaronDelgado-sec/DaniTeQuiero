from pathlib import Path
import base64,json,re
root=Path(__file__).parent
# Fail fast if required scene images or web scripts are missing, including character-eye.
from PIL import Image
required=re.search(r"const names=(\[[^;]+?\]);",(root/'src/intro.js').read_text()).group(1)
for name in re.findall(r"'([^']+)'",required):
 f=root/'assets'/f'{name}.jpg'
 if not f.is_file(): raise FileNotFoundError(f)
 with Image.open(f) as im: im.verify()
html=(root/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="src/style.css">','<style>'+ (root/'src/style.css').read_text()+'</style>')
assets={n:'data:image/png;base64,'+base64.b64encode((root/f'assets/{n}-sprites.png').read_bytes()).decode() for n in ('chica','chico')}
for f in (root/'assets').iterdir():
 if f.suffix=='.jpg' or f.name=='boy.png' or f.stem.startswith('sprite-') or f.stem=='sit-pose':
  assets['intro-'+f.stem]='data:image/'+('jpeg' if f.suffix=='.jpg' else 'png')+';base64,'+base64.b64encode(f.read_bytes()).decode()
embedded='<script>window.EMBEDDED_QUESTIONS='+json.dumps(json.loads((root/'questions.json').read_text()),ensure_ascii=False).replace('</','<\\/')+';window.EMBEDDED_ASSETS='+json.dumps(assets)+';</script>'
html=html.replace('<script src="src/core.js?v=selector-20-2"></script>',embedded+'<script src="src/core.js?v=selector-20-2"></script>')
html=re.sub(r'<script src="([^\"]+)"></script>',lambda m:'<script>\n'+(root/m[1].split("?",1)[0]).read_text()+'\n</script>',html)
(root/'Nuestra-historia.html').write_text(html,encoding='utf-8')
print('Versión autónoma generada:', (root/'Nuestra-historia.html').stat().st_size,'bytes')
