#!/usr/bin/env python3
"""Bring a new version of the game into this repository and give it the next build number.

  python3 tools/update.py <folder with index.html and art/> <version, such as 0.13.0>

Copies the page and art, adds the app parts (icon, version badge, updates, offline copy) and
raises the build number by one. Commit and push to main afterwards; players then see
"Build N is ready" on the menu. Do not edit index.html, sw.js or version.json by hand."""
import json, re, shutil, sys
from datetime import date
from pathlib import Path
src, version, root = Path(sys.argv[1]), sys.argv[2], Path(__file__).resolve().parent.parent
assert re.fullmatch(r'\d+\.\d+\.\d+', version), 'version looks like 0.13.0'
assert src.resolve() != root, 'give the folder of the new game version, not this repository'
vf = root / 'version.json'
build = (json.loads(vf.read_text())['build'] if vf.exists() else 0) + 1
info = {'version': version, 'build': build, 'date': date.today().isoformat()}

def once(html, old, new):
    assert html.count(old) == 1, f'expected exactly one {old!r} in the game page'
    return html.replace(old, new)

html = (src / 'index.html').read_text(encoding='utf-8')
html = re.sub(r'<meta name="claude:search"[^>]*>\n', '', html)
html = re.sub(r'<title>.*?</title>', '<title>Tint Rush</title>', html, count=1)
html, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<link rel="stylesheet" href="fonts/fonts.css">', html)
assert n == 1, 'font link not found'
html = once(html, '<meta name="viewport"', '''<meta name="robots" content="noindex">
<meta name="description" content="Mix it, hammer it shut, slide it over. Run the paint counter before the customers lose their patience.">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Tint Rush">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="theme-color" content="#1c0f2b">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" href="icons/icon-192.png">
<meta name="viewport"''')
html = once(html, '</head>', '<link rel="stylesheet" href="app/app.css"></head>') if '</head>' in html else once(html, '</style>', '</style>\n<link rel="stylesheet" href="app/app.css">')
html = once(html, '</body>', f'<script>window.APP_VERSION={json.dumps(info)}</script>\n<script src="app/app.js"></script>\n</body>')

if (root / 'art').exists(): shutil.rmtree(root / 'art')
shutil.copytree(src / 'art', root / 'art')
(root / 'index.html').write_text(html, encoding='utf-8')
vf.write_text(json.dumps(info) + '\n')
files = ['./', 'manifest.webmanifest', 'app/app.js', 'app/app.css'] + sorted(
    p.relative_to(root).as_posix() for d in ('art', 'fonts', 'icons') for p in (root / d).rglob('*') if p.is_file())
sw = (root / 'app/sw.template.js').read_text().replace('__BUILD__', str(build)).replace('__FILES__', json.dumps(files))
(root / 'sw.js').write_text(sw)
print(f'v{version} build {build}, {len(files)} files')
