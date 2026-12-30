"""Dibuja img/ultimos.svg y img/ultimos-movil.svg con el trabajo público más reciente.

Solo usa la biblioteca estándar. Si GitHub falla, termina con error y no toca las imágenes.
"""
import base64, json, os, pathlib, re, urllib.request
from html import escape

USUARIO = 'DevOkana'
OCULTOS = {'DevOkana', 'gitbridge-old', 'WebPuerta', 'Esp32RFID_with_Server', 'WebSocket-Temperatura-Sensor'}
FORKS = {'llama-swap'}  # forks con trabajo propio; los demás no salen
NOMBRES = {'llama-swap': 'Fulcro (fork)', 'gitbridge': 'GitBridge', 'Automation_with_python': 'Automatización',
           'Herramienta-de-Ejecucion-y-Comparacion-de-Sentencias-SQL': 'Comparador SQL',
           'Monitor-de-Calidad-del-Aire-con-ESP32': 'Monitor de aire', 'Tienda-Libros': 'Tienda de libros'}
CUANTOS, POR_REPO = 5, 3
MESES = 'ene feb mar abr may jun jul ago sep oct nov dic'.split()
AQUI = pathlib.Path(__file__).parent
IMG = AQUI.parent.parent / 'img'


def pide(ruta):
    cab = {'Accept': 'application/vnd.github+json', 'User-Agent': 'perfil-readme'}
    if os.environ.get('GITHUB_TOKEN'):
        cab['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com/' + ruta, headers=cab), timeout=30) as r:
        return json.load(r)


def trabajos():
    repos = [r for r in pide(f'users/{USUARIO}/repos?per_page=100&sort=pushed')
             if r['name'] not in OCULTOS and not r['private'] and r['size'] and (not r['fork'] or r['name'] in FORKS)]
    todo = []
    for r in repos[:8]:
        n, suyos = r['name'], []
        for v in pide(f'repos/{USUARIO}/{n}/releases?per_page=5'):
            if not v['draft']:
                suyos.append((v['published_at'], n, 'Versión ' + v['tag_name'], True))
                break
        for c in pide(f'repos/{USUARIO}/{n}/commits?author={USUARIO}&per_page=10'):
            asunto = re.sub(r'\s*\(#\d+\)$', '', c['commit']['message'].split('\n')[0]).strip()
            if asunto and not asunto.startswith('Merge '):
                suyos.append((c['commit']['author']['date'], n, asunto, False))
        todo += sorted(suyos, reverse=True)[:POR_REPO]
    return sorted(todo, reverse=True)[:CUANTOS]


def corta(t, n):
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0].rstrip(' ,:;') + '…'


def dibuja(filas, movil):
    w, paso, y0 = (430, 62, 62) if movil else (860, 38, 60)
    h = y0 + paso * len(filas) + 14
    letra = base64.b64encode((AQUI / 'platypi.woff2').read_bytes()).decode()
    css = (f'@font-face{{font-family:P;src:url(data:font/woff2;base64,{letra});font-weight:300 800}}text{{font-family:P,Georgia,serif}}'
           '@keyframes sale{from{opacity:0;transform:translateX(-14px)}}.f{animation:sale .5s backwards}'
           '@keyframes led{0%,45%{opacity:1}55%,95%{opacity:.25}}.l{animation:led 1.8s infinite}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    s = (f'<rect width="{w}" height="{h}" rx="14" fill="#16191c"/><rect x="10" y="10" width="{w-20}" height="{h-20}" rx="6" fill="#0b0d0f"/>'
         f'<rect x="10" y="10" width="{w-20}" height="3" fill="#00a870"/><text x="26" y="40" font-size="{20 if movil else 18}" font-weight="650" fill="#f8f9fa">Últimos trabajos</text>')
    for k, (fecha, repo, texto, version) in enumerate(filas):
        y = y0 + k * paso
        dia = f'{int(fecha[8:10])} {MESES[int(fecha[5:7]) - 1]} {fecha[:4]}'
        nombre, color = escape(corta(NOMBRES.get(repo, repo.replace('-', ' ').replace('_', ' ')), 18)), '#3ddc9f' if version else '#dee2e6'
        s += f'<g class="f" style="animation-delay:{.25 * k + .2:.2f}s"><circle class="l" cx="32" cy="{y+13}" r="4" fill="{"#12d68c" if version else "#5aa9f0"}" style="animation-delay:-{k * .4:.1f}s"/>'
        if movil:
            s += (f'<text x="46" y="{y+19}" font-size="18" font-weight="650" fill="#f8f9fa">{nombre}</text><text x="{w-24}" y="{y+19}" font-size="15" text-anchor="end" fill="#adb5bd">{dia}</text>'
                  f'<text x="46" y="{y+42}" font-size="16.5" fill="{color}">{escape(corta(texto, 40))}</text></g>')
        else:
            s += (f'<text x="46" y="{y+19}" font-size="16.5" font-weight="650" fill="#f8f9fa">{nombre}</text><text x="196" y="{y+19}" font-size="16.5" fill="{color}">{escape(corta(texto, 64))}</text>'
                  f'<text x="{w-26}" y="{y+19}" font-size="15" text-anchor="end" fill="#adb5bd">{dia}</text></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Últimos trabajos">'
            f'<title>Últimos trabajos</title><style>{css}</style>{s}</svg>\n')


if __name__ == '__main__':
    filas = trabajos()
    if not filas:
        raise SystemExit('GitHub no ha devuelto ningún trabajo: dejo las imágenes como están.')
    nuevas = {'ultimos.svg': dibuja(filas, False), 'ultimos-movil.svg': dibuja(filas, True)}
    for nombre, svg in nuevas.items():
        (IMG / nombre).write_text(svg, encoding='utf-8')
    for f in filas:
        print(*f)
