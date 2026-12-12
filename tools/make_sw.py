"""Erzeugt sw.js neu. Nach jeder Änderung an der App ausführen: python3 tools/make_sw.py
Die Versionskennung ergibt sich aus dem Inhalt aller Dateien, darum holen sich Geräte Änderungen beim nächsten Start."""
import os, hashlib, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
files = ['./', 'index.html', 'manifest.webmanifest'] + [d + '/' + f for d in ['lib', 'fonts', 'icons', 'ocr'] for f in sorted(os.listdir(R + d))]
h = hashlib.sha256()
for f in files[1:]: h.update(open(R + f, 'rb').read())
ver = h.hexdigest()[:10]
tpl = open(R + 'tools/sw.template.js', encoding='utf-8').read()
open(R + 'sw.js', 'w', encoding='utf-8').write(tpl.replace('__VERSION__', 'zr-' + ver).replace('__FILES__', json.dumps(files, indent=1)))
print('sw.js', ver, len(files), 'Dateien')
