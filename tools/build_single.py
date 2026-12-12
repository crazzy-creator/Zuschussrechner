"""Baut den Zuschussrechner als eine einzige HTML-Datei (alles eingebettet, kein Server, kein Netz)."""
import base64, gzip, re, sys
import os
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else SITE + 'dist/Zuschussrechner.html'
s = open(SITE + 'index.html', encoding='utf-8').read()

def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a[:80], s.count(a))
    s = s.replace(a, b)

# 1) Schriften als data:-URLs
for f in ['inter-latin-400-normal', 'inter-latin-500-normal', 'inter-latin-600-normal', 'source-serif-4-latin-600-normal']:
    b = base64.b64encode(open(SITE + 'fonts/' + f + '.woff2', 'rb').read()).decode()
    rep('url(fonts/%s.woff2)' % f, 'url(data:font/woff2;base64,%s)' % b)

# 2) Dateien gzip+base64 in nicht ausgeführte <script type="text/plain">-Blöcke
files = ['lib/pdf-lib.min.js', 'lib/jspdf.umd.min.js', 'ocr/tesseract.min.js', 'ocr/worker.min.js',
         'ocr/tesseract-core-simd-lstm.wasm.js', 'ocr/deu.js']
forms = re.findall(r"file:'(forms/[^']+\.pdf)'", s)
files += sorted(set(forms))
blocks, idx = [], {}
for i, f in enumerate(files):
    data = open(SITE + f, 'rb').read()
    gz = gzip.compress(data, 9)
    idx[f] = 'emb%d' % i
    blocks.append('<script type="text/plain" id="emb%d">%s</script>' % (i, base64.b64encode(gz).decode()))

shim = '''<script>
// Eingebettete Dateien (gzip, base64) – die App braucht kein Internet und keinen Server
const EMB_IDX = %s;
const EMB_CACHE = {}, EMB_URL = {};
function embB64(s){ const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
function embPath(u){ u = String(u); try { const base = new URL('.', document.baseURI).href; if (u.startsWith(base)) u = u.slice(base.length); } catch (e) {} return u.replace(/^\\.?\\//, '').split('#')[0]; }
async function embBytes(path){ path = embPath(path); const id = EMB_IDX[path]; if (!id) return null; if (EMB_CACHE[path]) return EMB_CACHE[path];
  const gz = embB64(document.getElementById(id).textContent.trim());
  const buf = new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return EMB_CACHE[path] = buf; }
async function embURL(path){ path = embPath(path); if (EMB_URL[path]) return EMB_URL[path]; const b = await embBytes(path); if (!b) return null;
  return EMB_URL[path] = URL.createObjectURL(new Blob([b], {type: path.endsWith('.js') ? 'text/javascript' : 'application/pdf'})); }
const _fetch = window.fetch ? window.fetch.bind(window) : null;
window.fetch = async (u, o) => { const p = embPath(u && u.url ? u.url : u); if (EMB_IDX[p]) { const b = await embBytes(p); return new Response(b.slice(), {status: 200}); } if (!_fetch) throw new Error('offline'); return _fetch(u, o); };
const STANDALONE = true;
</script>
''' % repr(idx).replace("'", '"')

# 3) Skripte aus den eingebetteten Dateien laden
rep("function loadScript(src){ return new Promise((res, rej) => { const s = document.createElement('script'); s.src = src;",
    "function loadScript(src){ return embURL(src).then(u => new Promise((res, rej) => { const s = document.createElement('script'); s.src = u || src;")
rep("s.onerror = () => rej(new Error('Datei nicht ladbar: ' + src)); document.head.appendChild(s); }); }",
    "s.onerror = () => rej(new Error('Datei nicht ladbar: ' + src)); document.head.appendChild(s); })); }")
rep("function loadPDF(){ return new Promise((res, rej) => { if (window.jspdf) return res(window.jspdf); const s = document.createElement('script'); s.src = 'lib/jspdf.umd.min.js'; s.onload = () => res(window.jspdf);",
    "function loadPDF(){ return new Promise((res, rej) => { if (window.jspdf) return res(window.jspdf); loadScript('lib/jspdf.umd.min.js').then(() => res(window.jspdf), () => rej(new Error('PDF-Bibliothek konnte nicht geladen werden'))); return; const s = document.createElement('script'); s.onload = () => res(window.jspdf);")
rep("return Tesseract.createWorker([{code: 'deu', data}], 1, {workerPath: base + 'worker.min.js', corePath: base,",
    "return Tesseract.createWorker([{code: 'deu', data}], 1, {workerPath: URL.createObjectURL(new Blob([await embBytes('ocr/tesseract-core-simd-lstm.wasm.js'), '\\n', await embBytes('ocr/worker.min.js')], {type: 'text/javascript'})), corePath: 'eingebettet.js',")

# 4) Texte für die Offline-Datei
rep('''<li><b>Kein Upload.</b> Die App sendet keine Daten ins Internet: keine Eingaben, keine Fotos, keine Formulare. Es gibt kein Konto und keinen Server, der deine Daten bekommt.</li>''',
    '''<li><b>Kein Internet nötig.</b> Diese Datei enthält die komplette App mit Texterkennung und Schriften. Sie baut von sich aus keine Verbindung ins Internet auf und sendet nichts – keine Eingaben, keine Fotos, keine Formulare. Formulare holst du einmal selbst von den offiziellen Seiten, danach bleiben sie verschlüsselt in der App.</li>''')
rep('''<li><b>Nur Download.</b> Aus dem Internet lädt die App nur sich selbst herunter, mit Texterkennung und Schriften. Formulare holst du selbst von den offiziellen Seiten der Behörden. Die Richtung ist immer Internet → Gerät, nie umgekehrt.</li>''',
    '''<li><b>Kein Anbieter dazwischen.</b> Die Datei liegt bei dir und wird direkt auf dem Gerät geöffnet. Niemand bekommt mit, wann du sie benutzt.</li>''')
rep('''  <p class="small mut" id="privHost">Flugmodus: Ist die App einmal geöffnet und entsperrt, läuft sie danach auch ohne Internet weiter. Die App liegt auf claude.ai (Anthropic). Beim Öffnen sieht der Server nur, dass die Seite abgerufen wurde – nicht, was du einträgst. Ganz ohne Server geht es mit der Offline-Datei.</p>''',
    '''  <p class="small mut">Funktioniert auch im Flugmodus. Nur wenn du einen Link zu einem Amt oder ein Formular zum Herunterladen antippst, öffnet sich eine fremde Webseite.</p>''')
rep('<span class="tab-red">Sachsen &amp; Bayern · Stand 2026</span>', '<span class="tab-red">Sachsen &amp; Bayern · Stand 2026 · Offline-Datei</span>')
rep("'Deine Daten bleiben verschlüsselt auf diesem Gerät. Es gibt keinen Server.'", "'Deine Daten bleiben verschlüsselt auf diesem Gerät. Diese Datei braucht kein Internet.'")

s = re.sub(r'\n<link rel="manifest"[^>]*>', '', s)
# 5) zusammensetzen: Shim vor dem App-Skript, Daten ans Ende
i = s.index('<script>')
s = s[:i] + shim + s[i:]
j = s.rindex('</body>')
s = s[:j] + '\n'.join(blocks) + '\n' + s[j:]
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(s)
print(OUT, round(len(s.encode()) / 1e6, 1), 'MB', len(files), 'Dateien')
