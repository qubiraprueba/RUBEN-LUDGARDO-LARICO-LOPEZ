"""Arma web/index.html: toma el diseño bordado de MI_BODA_1, lo pasa a verde oliva + palo rosa
y le pone los textos de Rubén & Regina (herramientas/secciones.html).

Uso: python herramientas/armar.py
Imágenes opcionales (ver PROMPTS_CHATGPT.md): si existen en web/a/deco/, se usan solas al volver a armar.
"""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DECO = os.path.join(RAIZ, 'web', 'a', 'deco')
base = open(os.path.join(RAIZ, '..', 'MI_BODA_1', 'web', 'index.html'), encoding='utf8').read()


def cambia(txt, a, b, veces=1):
    assert txt.count(a) >= 1, 'No está en la base: ' + a[:80]
    if veces:
        assert txt.count(a) == veces, f'{txt.count(a)} veces: {a[:80]}'
    return txt.replace(a, b)


def deco(nombre):
    for ext in ('webp', 'png'):
        if os.path.exists(os.path.join(DECO, f'{nombre}.{ext}')):
            return f'/a/deco/{nombre}.{ext}'
    return None


cab, resto = base.split('<template id="dc">')
cuerpo, cola = resto.split('</template>')

# ---------- secciones de la base ----------
trozos = re.split(r'(?=<section\b)', cuerpo)
assert len(trozos) == 9, len(trozos)
portada, cuenta, historia, _lugar, programa, vestimenta, _regalos, confirmar = trozos[1:]
antes = trozos[0]
i = confirmar.index('<footer')
confirmar, pie = confirmar[:i], confirmar[i:]

adorno = re.search(r'<svg class="rev-fade"[^>]*viewBox="0 0 240 40".*?</svg>', programa, re.S).group(0)
esquinas = ''.join(re.findall(r'<svg class="rev-fade"[^>]*viewBox="0 0 90 90".*?</svg>', programa, re.S))
if deco('esquina'):
    est = 'position:absolute;top:0;width:112px;height:auto;pointer-events:none;'
    img = f'<img class="rev-fade" src="{deco("esquina")}" alt="" loading="lazy" style="{est}'
    nuevas = img + 'left:0">' + f'<span class="rev-fade" style="{est}right:0"><img src="{deco("esquina")}" alt="" loading="lazy" style="display:block;width:100%;transform:scaleX(-1)"></span>'
else:
    nuevas = esquinas
if deco('separador'):
    adorno_n = f'<img class="rev-fade" src="{deco("separador")}" alt="" loading="lazy" style="width:220px;height:auto;margin:4px 0 6px">'
else:
    adorno_n = adorno
paloma = (f'<img src="{deco("paloma")}" alt="Q. E. P. D." style="width:34px;height:auto">' if deco('paloma') else
          '<svg role="img" aria-label="Paloma, en su memoria" width="34" height="30" viewBox="0 0 34 30"><g fill="#FFFDF9" stroke="#9A6A6E" stroke-width="1" stroke-linejoin="round" stroke-linecap="round">'
          '<path d="M3 11.5L6.6 9.6C8 7.4 11 7.4 12.6 9.6C15 13 19 14.4 23 14.8L32 13.4L27.4 18.2C24 22.6 17 23.8 12 20.6C8.6 18.4 7.2 15 6.8 12.2Z"/>'
          '<path d="M13 13.4C13 7.6 17 2.6 24.6 1.2C23.8 3 24 4.2 24.6 5.2C23.4 6 23 7.2 23.4 8.6C22 9.4 21.6 10.8 21.8 12.4C20 15.8 15.6 16.6 13 13.4Z"/>'
          '</g><circle cx="8.8" cy="10.6" r=".8" fill="#5C4A3E"/>'
          '<path d="M4 12.4C2.6 15 2.4 17.4 3.2 20" fill="none" stroke="#5E6D38" stroke-width="1.1" stroke-linecap="round"/>'
          '<path d="M3 15.2l-2.4-.6M2.8 17.4l2.6-.2M3 19.4l-2 .4" stroke="#6E7D43" stroke-width="1.6" stroke-linecap="round"/></svg>')

mias = dict(re.findall(r'<!--#(\w+)-->\n(.*?)(?=<!--#|\Z)', open(os.path.join(AQUI, 'secciones.html'), encoding='utf8').read(), re.S))
for k in mias:
    mias[k] = mias[k].replace('[[ESQUINAS]]', nuevas).replace('[[ADORNO]]', adorno_n).replace('[[PALOMA]]', paloma)

if deco('ramo'):
    mias['mensaje'] = mias['mensaje'].replace('</section>', f'<img class="rev-zoom" src="{deco("ramo")}" alt="" loading="lazy" style="width:210px;height:auto;margin-top:10px"></section>')

# ---------- textos sobre la base ----------
portada = cambia(portada, 'aria-label="Marcos y Meliza en el jardín"', 'aria-label="Regina y Rubén besándose a la salida de la iglesia, entre pétalos"')
portada = cambia(portada, 'CON TODO NUESTRO AMOR<br>TE INVITAMOS A LA BODA DE', 'NUESTRO ANIVERSARIO')
# «Bodas de Papel» va arriba de los nombres
portada = re.sub(r'(<p class="escribe"[^>]*0\.9s[^>]*>)Marcos &amp; Meliza</p>\s*(<p class="escribe"[^>]*2\.2s[^>]*>)Nuestra Boda</p>',
                 lambda m: m.group(2).replace('2.2s', '0.9s').replace('28px', '34px').replace('#2F3A22', '#8C4C55') + 'Bodas de Papel</p>\n'
                 + m.group(1).replace('0.9s', '2.2s').replace('#2F3A22', '#3F5226') + 'Rubén &amp; Regina</p>', portada)
portada = cambia(portada, 'top: 656px', 'top: 666px').replace('font-size: 34px', 'font-size: 31px').replace('font-size: 50px', 'font-size: 48px')
assert 'Bodas de Papel' in portada and 'Meliza' not in portada

cuenta = cambia(cuenta, 'A NUESTRA BODA · M &amp; M', 'BODAS DE PAPEL · R &amp; R')
cuenta = cambia(cuenta, '¡Hoy nos casamos!', '¡Hoy celebramos!')
cuenta = cambia(cuenta, 'Celebremos juntos el capítulo más hermoso de nuestra historia.', 'Domingo 10 de enero de 2027')

historia = cambia(historia, 'Nuestro amor en pocos capítulos', 'Los recuerdos de nuestra boda')
historia = cambia(historia, 'Marcos &amp; Meliza', 'Rubén &amp; Regina')
historia = historia.replace('background: rgba(255,255,255,0.16)', 'background: rgba(255,255,255,0.22)')
FOTOS = {  # carrusel de la base: (etiqueta vieja, etiqueta nueva, fotos)
    'retrato': (None, None, ['retrato-1', 'retrato-2']),
    'fiestas': ('PREPARATIVOS', 'LA IGLESIA', ['iglesia-1', 'iglesia-2']),
    'paseos': ('>EL SÍ<', '>EL SÍ<', ['si-1', 'si-2']),
    'familia': ('EN FAMILIA', 'EL VALS', ['vals-1', 'vals-2']),
    'hoy': ('LA FIESTA', 'LA FIESTA', ['fiesta-1']),
}
css_fotos = ''
for n, (viejo, nuevo, fotos) in FOTOS.items():
    if viejo:
        historia = cambia(historia, viejo, nuevo)
    lamina = '<div class="fx-%s" style="flex: 0 0 100%%; height: 100%%; scroll-snap-align: center; scroll-snap-stop: always"></div>'
    historia, c = re.subn(r'(?:<div class="fx-%s-\d+"[^>]*></div>)+' % n, ''.join(lamina % f for f in fotos), historia)
    assert c == 1, n
    css_fotos += ''.join(f'.fx-{f}{{background:#EFDCD8 url(/a/{f}.jpg) 50% 40%/cover no-repeat}}' for f in fotos)
historia = historia.replace('</section>', mias['todos'] + '</section>')

programa = cambia(programa, 'de nuestro gran día', 'de nuestro aniversario')
if deco('esquina'):
    programa, confirmar = programa.replace(esquinas, nuevas), confirmar.replace(esquinas, nuevas)

vestimenta = cambia(vestimenta, 'CÓDIGO DE VESTIMENTA', 'VESTIMENTA')
vestimenta = re.sub(r'font-size: 52px([^>]*)>Formal</p>', r'font-size: 44px\1>Formal y elegante</p>', vestimenta)
COLORES = [('azul', '#A9B8CA'), ('verde salvia', '#A8B59D'), ('negro', '#000000'), ('crema', '#F5F1E4'), ('rojo', '#FF0000'), ('rosado', '#E7B7B7')]
bolitas = ('<div role="img" aria-label="Colores: ' + ', '.join(c[0] for c in COLORES) + '" style="display: flex; justify-content: center; gap: 9px; margin: 12px 0 4px">'
           + ''.join(f'<span style="width: 34px; height: 34px; border-radius: 50%; background: {c[1]}; border: 2px solid #FFFFFF; box-shadow: 0 2px 5px rgba(47,58,28,0.35)"></span>' for c in COLORES) + '</div>')
vestimenta, c = re.subn(r'Damas: vestido largo.*?</span></p>', lambda m: 'Nos encantaría que nos acompañaran vistiendo de manera formal y elegante.</p>' + bolitas, vestimenta, flags=re.S)
assert c == 1
vestimenta = vestimenta.replace('margin: 30px 24px 0', 'margin: 46px 24px 0').replace('background: #EEF4E2', 'background: #FBF3F0').replace('#B9CD97', '#DDAFB0')

confirmar = cambia(confirmar, 'background: rgba(200,214,172,0.3)', 'background: rgba(250,205,205,0.5)')
confirmar = cambia(confirmar, 'en tu honor', 'para ti')
confirmar = cambia(confirmar, '¡Gracias, {{nombreCorto}}!', '¡Muchas gracias!')
j = confirmar.rindex('</section>')
confirmar = confirmar[:j] + mias['pase'] + confirmar[j:]

pie = cambia(pie, '…y vivieron felices', '…y la historia continúa')
pie = cambia(pie, 'MARCOS &amp; MELIZA', 'RUBÉN &amp; REGINA')
pie = cambia(pie, '>REGALOS</a>', '>REGALO</a>')

antes = cambia(antes, 'white-space: nowrap; border-radius: 999px; background: rgba(246,249,239,0.88)', 'width: max-content; max-width: 84%; box-sizing: border-box; border-radius: 22px; background: rgba(251,243,240,0.94)')

cuerpo = ''.join([antes, portada, cuenta, mias['mensaje'], historia, mias['padres'], mias['lugares'], programa, vestimenta,
                  '\n', '<div style="height: 40px"></div>', mias['adultos'], mias['regalos'], confirmar, pie])

# ---------- coronas (tema de la base) → corazón en la portada y monograma R&R en los sellos ----------
COR = 'M210 116C196 105 193 98 193 92C193 85 198 81 203 81C207 81 209 84 210 87C211 84 213 81 217 81C222 81 227 85 227 92C227 98 224 105 210 116Z'
MONO = '<text x="{x}" y="{y}" text-anchor="middle" font-family="Cinzel, serif" font-weight="600" font-size="{t}" fill="#F7E4E0">R&amp;R</text>'
for patron, nuevo in [
    (r'<path d="M197 112L194 88[^>]*/>\s*<rect x="196" y="112"[^>]*/>\s*<circle cx="210" cy="80"[^>]*/>', f'<path d="{COR}" fill="#C98F93" stroke="#8C4C55" stroke-width=".9" stroke-dasharray="1.8 .8"/>'),
    (r'<path d="M123 147L122 138[^>]*/>', MONO.format(x=130, y=144.8, t=8)),
    (r'<path d="M25 45L23 29[^>]*/>\s*<rect x="25" y="47"[^>]*/>', MONO.format(x=37, y=42.5, t=15)),
    (r'<svg aria-hidden="true" width="52" height="39" viewBox="0 0 64 48".*?</svg>', f'<svg aria-hidden="true" width="40" height="42" viewBox="191 79 38 39"><path d="{COR}" fill="#C98F93" stroke="#8C4C55" stroke-width="1" stroke-dasharray="1.8 .8"/></svg>'),
]:
    cuerpo, c = re.subn(patron, lambda m: nuevo, cuerpo, flags=re.S)
    assert c == 1, patron

# ---------- palo rosa: las flores crema se bordan en rosa; los títulos caligráficos, en rosa profundo ----------
ROSA = {'#C9BE9C': '#B9777C', '#EAE2CC': '#DBA5A7', '#F4EFE0': '#EBC5C3', '#FBF8EE': '#F8E3DF', '#DCD3BA': '#C98F93'}
for a, b in ROSA.items():
    cuerpo = cuerpo.replace(a, b)
cuerpo = re.sub(r"(font-family: 'Great Vibes', cursive; font-size: 4[46]px; line-height: 1\.1; color: )#3F5226", r'\1#8C4C55', cuerpo)

# ---------- cabecera ----------
cab = re.sub(r'<title>.*?</title>', '<title>Bodas de Papel · Rubén &amp; Regina</title>', cab)
cab = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="Rubén y Regina te invitan a celebrar su primer aniversario. Domingo 10 de enero de 2027, Arequipa.">', cab)
cab = re.sub(r'<meta property="og:title"[^>]*>', '<meta property="og:title" content="Nuestro Aniversario · Bodas de Papel · Rubén &amp; Regina">', cab)
cab = re.sub(r'<meta property="og:description"[^>]*>', '<meta property="og:description" content="Domingo 10 de enero de 2027 · Abre tu invitación">', cab)
cab = re.sub(r'\.fx-[a-z]+-\d+\{[^}]*\}', '', cab)
for a, b in {'d192d68e52e97bdb85e09e07087d2468.webp': 'lazo-quieto.webp', '5f3db68a8fa484e5d626c933cc4b0d73.webp': 'lazo-desata.webp', '86ca6db8fe728776d4360789e4caac66.jpg': 'lino.jpg'}.items():
    cab = cab.replace(a, b)
cab = re.sub(r'\?v=[0-9a-f]+', '', cab).replace('/mi-boda-1/', '/')
icono = ("<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='191 79 38 39'%3E%3Cpath fill='%23C98F93' d='"
         + COR + "'/%3E%3C/svg%3E\">\n")
cab = cab.replace('</head>', icono + '<style>' + css_fotos + '''
body{font-variant-numeric:lining-nums}
.titulo{margin:0;font-family:'Great Vibes',cursive;font-size:46px;line-height:1.1;color:#8C4C55;text-wrap:balance}
.pareja{width:100%;max-width:330px;box-sizing:border-box;margin-top:12px;padding:20px 16px;border-radius:14px;background:rgba(252,247,242,.94);border:1px solid #E3BFBD;outline:1.5px dashed #C98F93;outline-offset:-6px;box-shadow:0 3px 10px rgba(47,58,28,.12)}
.pareja p{margin:0;font-size:20px;font-weight:600;line-height:1.3;color:#2F3A22}
.pareja span[aria-hidden]{font-family:'Great Vibes',cursive;font-size:26px;line-height:1.1;color:#8C4C55}
.foto-lugar{width:100%;max-width:350px;box-sizing:border-box;padding:9px;border-radius:176px 176px 16px 16px;background:#FBF3F0;border:1px solid #DDAFB0;outline:1.5px dashed #C98F93;outline-offset:-6px;box-shadow:0 5px 16px rgba(47,58,28,.25)}
.foto-lugar img{display:block;width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;border-radius:167px 167px 9px 9px}
.boton{display:inline-flex;align-items:center;justify-content:center;min-height:48px;margin-top:10px;padding:0 26px;border:0;border-radius:999px;background:#56663D;color:#F7F1E3;font-family:Cinzel,serif;font-size:12px;font-weight:600;letter-spacing:2px;text-decoration:none;cursor:pointer;transition:background .2s,transform .15s}
.boton:active{transform:scale(.97)}.boton.claro{background:#F7E4E0;color:#3F4A26}
@media (hover:hover){.boton:hover{background:#3F5226;color:#F7F1E3}.boton.claro:hover{background:#FFFFFF;color:#2F3A22}}
.tarjeta{display:flex;flex-direction:column;align-items:center;gap:4px;padding:26px 20px 22px;text-align:center;border-radius:14px;background:rgba(252,247,242,.95);border:1px solid #E3BFBD;outline:1.5px dashed #C98F93;outline-offset:-6px;box-shadow:0 3px 10px rgba(47,58,28,.12)}
.tarjeta p{margin:0}.opcion{font-size:25px;font-weight:600;color:#2F3A22}.dato{font-size:27px;font-weight:600;letter-spacing:1px;color:#8C4C55;font-variant-numeric:lining-nums tabular-nums;user-select:all}
.nota{font-size:16px;line-height:1.4;color:#4F5A3D}.qr{margin-top:16px;border-radius:10px;background:#fff;box-shadow:0 2px 8px rgba(47,58,28,.18)}
.enlace{display:inline-flex;align-items:center;min-height:44px;font-size:17px;font-weight:600;text-decoration:underline;text-underline-offset:4px}
</style>
</head>''')

cola = cola.replace('/mi-boda-1/', '/')
html = cab + '<template id="dc">' + cuerpo + '</template>' + cola
for mal in ('Marcos', 'Meliza', 'mi-boda-1', '[[', 'Olivos'):
    assert mal not in html, mal
open(os.path.join(RAIZ, 'web', 'index.html'), 'w', encoding='utf8', newline='\n').write(html)
print('web/index.html', len(html) // 1024, 'KB')
