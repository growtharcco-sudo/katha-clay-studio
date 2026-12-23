"""Moving text and graphics. python film/overlay.py work/<id> <lang> base.mp4 out.mp4   |   ... <lang> --still t in.png out.png"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); W, lang = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 30
TL, UI = json.load(open(f'{W}/timeline.json')), json.load(open(f'{W}/ui.json'))
with sync_playwright() as p:
    ex = next((c for c in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable') if os.path.exists(c)), None)
    b = p.chromium.launch(executable_path=ex, args=['--no-sandbox', '--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto('file://' + H + '/' + UI.get('overlay', 'overlay.html')); pg.evaluate("document.fonts.load('800 40px Baloo','अ a').then(()=>document.fonts.ready).then(()=>1)")
    pg.evaluate('([a,b,c])=>init(a,b,c)', [TL, UI, lang]); shot = lambda t: (pg.evaluate(f'draw({t})'), pg.screenshot(type='png', omit_background=True))[1]
    if sys.argv[3] == '--still':
        from PIL import Image; import io
        o = Image.open(io.BytesIO(shot(float(sys.argv[4])))).convert('RGBA'); i = Image.open(sys.argv[5]).convert('RGBA').resize((1080, 1920)); i.alpha_composite(o); i.convert('RGB').save(sys.argv[6])
    else:
        n = round(TL['dur'] * FPS); e = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-i', sys.argv[3], '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-', '-i', f'{W}/mix_{lang}.' + ('wav' if os.path.exists(f'{W}/mix_{lang}.wav') else 'flac'), '-filter_complex', '[0:v][1:v]overlay=format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-maxrate', '14M', '-bufsize', '28M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sys.argv[4]], stdin=subprocess.PIPE)
        for f in range(n): e.stdin.write(shot(f / FPS))
        e.stdin.close(); sys.exit(e.wait())
    b.close()
