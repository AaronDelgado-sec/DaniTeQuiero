from pathlib import Path
import base64,json,re
root=Path(__file__).parent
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
