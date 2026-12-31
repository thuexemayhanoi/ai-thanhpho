"""Bundle the viewer into one HTML file. Usage: python tools/offline.py /path/to/Phong-Duyet-AI.html"""
import base64,json,re,sys
from pathlib import Path
html=Path('index.html').read_text()
files=sorted(list(Path('art').glob('*/*.webp'))+list(Path('audio').glob('*.wav'))+list(Path('voices').glob('*.wav')))
data={p.as_posix():'data:'+('audio/wav' if p.suffix=='.wav' else 'image/webp')+';base64,'+base64.b64encode(p.read_bytes()).decode() for p in files if 'masters' not in p.parts}
html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+Path(m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
html=html.replace('</head>','<script>window.embedded='+json.dumps(data)+'</script></head>')
out=Path(sys.argv[1]);out.parent.mkdir(exist_ok=True,parents=True)
out.write_text(html)
print(len(data),out.stat().st_size)
