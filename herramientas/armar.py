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
celdas = [''] * 4 + list(range(1, 32))  # el 1 de enero de 2027 cae viernes
dias = ''.join('<tr>' + ''.join('<td class="hoy"><svg aria-hidden="true" viewBox="191 79 38 39"><path fill="#A85560" d="M210 116C196 105 193 98 193 92C193 85 198 81 203 81C207 81 209 84 210 87C211 84 213 81 217 81C222 81 227 85 227 92C227 98 224 105 210 116Z"/></svg><b>10</b></td>' if d == 10 else f'<td>{d}</td>' for d in celdas[k:k + 7]) + '</tr>' for k in range(0, 35, 7))
cuenta = cuenta.replace('</section>', mias['calendario'].replace('[[DIAS]]', dias) + '</section>')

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

# ---------- cronograma (diseño de muestra del cliente): línea dorada con corazones e iconos en capas ----------
CRONOGRAMA = [  # hora, título, capas del icono (web/a/crono/), ancho y alto del icono
    ('11:30', 'Ceremonia Religiosa', ['iglesia'], 70, 104),
    ('14:00', 'Recepción Social', ['sobre', 'sobre-corazon'], 84, 87),
    ('14:30', 'Ceremonia', ['pareja'], 64, 110),
    ('15:00', 'Brindis', ['vino-izq', 'copa-izq', 'vino-der', 'copa-der', 'chispas'], 80, 102),
    ('15:15', 'Almuerzo', ['tenedor', 'plato', 'cuchillo'], 112, 77),
    ('16:00', 'Inicia la Fiesta', ['microfono', 'nota-1', 'nota-2', 'nota-3'], 82, 98),
    ('22:00', 'Despedida', ['auto'], 92, 102),
]
hitos = ''.join(
    f'<li class="hito rev-fade {"izq" if n % 2 == 0 else "der"}"><span class="linea" aria-hidden="true"></span><span class="rama" aria-hidden="true"></span>'
    '<svg class="cora" aria-hidden="true" width="30" height="26" viewBox="243 338 759 635"><path fill="#C9A05C" d="M622 973C600 960 243 690 243 530C243 420 330 338 435 338C520 338 590 390 625 458C660 390 730 338 815 338C920 338 1002 420 1002 525C1002 690 645 960 622 973Z"/></svg>'
    f'<div class="acto"><span class="ico" aria-hidden="true" style="width:{an}px;height:{al}px">' + ''.join(f'<img class="c-{c}" src="/a/crono/{c}.webp" alt="" width="{an}" height="{al}">' for c in capas)
    + f'</span><strong>{hora} hrs.</strong><em>{titulo}</em></div></li>'
    for n, (hora, titulo, capas, an, al) in enumerate(CRONOGRAMA))
programa = ('<section class="crono">' + nuevas + '<h2 class="revela titulo">Cronograma</h2><p class="lema">de nuestro aniversario</p>' + adorno_n
            + '<ol>' + hitos + '</ol></section>\n')
if deco('esquina'):
    confirmar = confirmar.replace(esquinas, nuevas)

COLORES = [('Azul', '#A9B8CA'), ('Salvia', '#A8B59D'), ('Negro', '#000000'), ('Crema', '#F5F1E4'), ('Rojo', '#FF0000'), ('Rosado', '#E7B7B7')]
bolitas = '<ul class="colores">' + ''.join(f'<li class="rev-zoom"><span style="background:{c}"></span>{n}</li>' for n, c in COLORES) + '</ul>'
flores = re.search(r'<svg ref="\{\{ver\}\}" class="aguarda flores".*?</svg>', vestimenta, re.S).group(0)
vestimenta = mias['vestimenta'].replace('[[COLORES]]', bolitas).replace('[[FLORES]]', flores)

confirmar = cambia(confirmar, 'background: rgba(200,214,172,0.3)', 'background: rgba(250,205,205,0.5)')
confirmar = cambia(confirmar, 'en tu honor', 'para ti')
confirmar = cambia(confirmar, '<p style="margin: 0; font-style: italic; font-size: 16px; color: #46582F">Antes del {{limiteTexto}}</p>', '<p class="limite">Hasta el <b>{{limiteTexto}}</b></p>')
confirmar = cambia(confirmar, '¡Gracias, {{nombreCorto}}!', '¡Muchas gracias!')
# la respuesta se envía una sola vez: sin botón para modificarla
confirmar, c = re.subn(r'<button type="button" onClick="\{\{editar\}\}".*?</button>', '<p style="margin: 0; font-style: italic; font-size: 16px; color: #5C6649">Tu respuesta ya quedó registrada.</p>', confirmar, flags=re.S)
assert c == 1
confirmar = cambia(confirmar, '<button type="submit"', '<p style="margin: 0; text-align: center; font-style: italic; font-size: 17px; line-height: 1.4; color: #46582F">Revisa bien tu respuesta: solo podrás enviarla una vez.</p>\n<button type="submit"')
j = confirmar.rindex('</section>')
confirmar = confirmar[:j] + mias['pase'] + confirmar[j:]

pie = cambia(pie, '…y vivieron felices', '…y la historia continúa')
pie = cambia(pie, 'MARCOS &amp; MELIZA', 'RUBÉN &amp; REGINA')
pie = cambia(pie, '>REGALOS</a>', '>REGALO</a>')

antes, c = re.subn(r'<div class="aviso"[^>]*><p class="latir"[^>]*>♪ Toca el lazo para abrir ♪</p></div>\n?', '', antes)  # el cliente pidió la portada sin ese texto
assert c == 1
antes, c = re.subn(r'(<button type="button" class="lazo".*?</button>)', r'\1\n<button type="button" class="aviso abrir-lazo" onClick="{{abrir}}"><span class="latir">ABRIR LAZO</span></button>', antes, flags=re.S)
assert c == 1
antes = cambia(antes, 'white-space: nowrap; border-radius: 999px; background: rgba(246,249,239,0.88)', 'width: max-content; max-width: 84%; box-sizing: border-box; border-radius: 22px; background: rgba(251,243,240,0.94)')

portada, c = re.subn(r'<sc-if value="\{\{portadaAbierta\}\}"', '<sc-if value="{{contenidoListo}}"', portada)
assert c == 1
cuerpo = ''.join([antes, portada, cuenta, mias['mensaje'], historia, mias['padres'], mias['lugares'], programa, vestimenta, mias['adultos'], mias['regalos'], confirmar, mias['libro'], pie])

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

# ---------- los adornos que se repiten (esquinas y separadores) pasan a imágenes: la página pesa menos y abre sin trabarse ----------
defs_base = re.search(r'<svg aria-hidden="true" width="0" height="0".*?</svg>', cuerpo, re.S).group(0)
defs_base = defs_base[defs_base.index('>') + 1:-6]
hechos = {}


def a_imagen(m):
    ancho, alto, vw, vh, est, dentro = m.groups()
    ancho, alto, vw, vh = map(float, (ancho, alto, vw, vh))
    if dentro not in hechos:
        hechos[dentro] = f'adorno-{len(hechos) + 1}.svg'
        usa = '<use' in dentro
        filtro = re.search(r'<filter id="bordado".*?</filter>', cuerpo, re.S).group(0)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{vw + 40:g}" height="{vh + 40:g}" viewBox="-20 -20 {vw + 40:g} {vh + 40:g}">'
               + (defs_base if usa else f'<defs>{filtro}</defs>') + dentro + '</svg>')
        open(os.path.join(RAIZ, 'web', 'a', hechos[dentro]), 'w', encoding='utf8', newline='\n').write(svg)
    k = ancho / vw
    return (f'<span class="rev-fade" aria-hidden="true" style="display: block; flex-shrink: 0; width: {ancho:g}px; height: {alto:g}px; {"" if "absolute" in est else "position: relative; "}{est}">'
            f'<img src="/a/{hechos[dentro]}" alt="" style="position: absolute; left: {-20 * k:g}px; top: {-20 * k:g}px; width: {(vw + 40) * k:g}px; height: {(vh + 40) * k:g}px; max-width: none"></span>')


cuerpo, c = re.subn(r'<svg class="rev-fade" aria-hidden="true" width="(\d+)" height="(\d+)" viewBox="0 0 (90|240) (90|40)" style="([^"]*)">(.*?)</svg>', a_imagen, cuerpo, flags=re.S)
assert c >= 25 and len(hechos) == 3, (c, len(hechos))

# ---------- cabecera ----------
cab = re.sub(r'<title>.*?</title>', '<title>Bodas de Papel · Rubén &amp; Regina</title>', cab)
cab = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="Rubén y Regina te invitan a celebrar su primer aniversario. Domingo 10 de enero de 2027, Arequipa.">', cab)
cab = re.sub(r'<meta property="og:title"[^>]*>', '<meta property="og:title" content="Nuestro Aniversario · Bodas de Papel · Rubén &amp; Regina">', cab)
cab = re.sub(r'<meta property="og:description"[^>]*>', '<meta property="og:description" content="Domingo 10 de enero de 2027 · Abre tu invitación">', cab)
SITIO = 'https://ruben-y-regina.qubirasac.software'
cab, c = re.subn(r'(<meta property="og:image" content=")[^"]*"', lambda m: m.group(1) + SITIO + '/a/portada-og.jpg"', cab)
assert c == 1, 'og:image'
cab = re.sub(r'\.fx-[a-z]+-\d+\{[^}]*\}', '', cab)
for a, b in {'d192d68e52e97bdb85e09e07087d2468.webp': 'lazo-quieto.webp', '5f3db68a8fa484e5d626c933cc4b0d73.webp': 'lazo-desata.webp', '86ca6db8fe728776d4360789e4caac66.jpg': 'lino.jpg'}.items():
    cab = cab.replace(a, b)
cab = re.sub(r'\?v=[0-9a-f]+', '', cab).replace('/mi-boda-1/', '/')
# fondo de color entero: sin la textura de malla
cab = cambia(cab, 'background-image:url(/a/lino.jpg);background-size:320px 320px;background-blend-mode:multiply', '')
cab = cambia(cab, 'background-image:url(/a/lino.jpg);background-size:320px 320px', '')
cab = cambia(cab, ', url(/a/lino.jpg);background-size:auto, auto, 320px 320px;', ';')
assert 'lino.jpg' not in cab
icono = ("<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='191 79 38 39'%3E%3Cpath fill='%23C98F93' d='"
         + COR + "'/%3E%3C/svg%3E\">\n")
cab = cab.replace('</head>', icono + '<style>' + css_fotos + '''
body{font-variant-numeric:lining-nums}
#app>div>section,#app>div>footer{flex-shrink:0}
html{-webkit-tap-highlight-color:transparent}button,a,.puerta,.lazo,.lazo *,.aviso{-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}button,a{touch-action:manipulation}
body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}input,textarea,.ventana{-webkit-user-select:text;user-select:text;-webkit-touch-callout:default}
.lazo:focus,.abrir-lazo:focus{outline:none}.abrir-lazo:focus-visible span{outline:2px solid #B8954A;outline-offset:3px}
.limite{margin:10px 0 12px;padding:9px 24px 10px;border-radius:999px;background:#8C4C55;color:#FFF8F3;outline:1.5px dashed #EBC9C7;outline-offset:-5px;box-shadow:0 3px 10px rgba(140,76,85,.28);font-size:22px;line-height:1.2;font-weight:600}.limite b{font-weight:700}
.titulo{margin:0;font-weight:400;font-family:'Great Vibes',cursive;font-size:46px;line-height:1.1;color:#8C4C55;text-wrap:balance}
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
.abrir-lazo{position:absolute;left:0;right:0;top:calc(50% + 35px + min(50vw,240px)*.846 + 2px);display:flex;justify-content:center;width:max-content;margin:0 auto;padding:6px;border:0;background:none;cursor:pointer;pointer-events:auto}
.abrir-lazo span{padding:15px 30px;border-radius:999px;background:#56663D;color:#F7F1E3;font-family:Cinzel,serif;font-size:14px;font-weight:600;letter-spacing:3px;box-shadow:0 4px 12px rgba(47,58,28,.35)}
.abriendo .abrir-lazo{pointer-events:none}
.almanaque{width:100%;max-width:330px;box-sizing:border-box;margin-top:18px;padding:24px 18px 26px;border-radius:14px;background:#FCF7F2;border:1px solid #E3BFBD;outline:1.5px dashed #C98F93;outline-offset:-6px;box-shadow:0 3px 10px rgba(47,58,28,.12)}
.mes{margin:0 0 8px;font-family:'Great Vibes',cursive;font-size:36px;line-height:1.1;color:#8C4C55}
.almanaque table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:20px;font-variant-numeric:lining-nums tabular-nums;color:#2F3A22}
.almanaque th{padding:7px 0;font-size:16px;font-weight:600;color:#5C6649;border-top:1px solid #C9D9AE;border-bottom:2px solid #56663D}
.almanaque td{height:39px;padding:0}.almanaque tbody::before{content:"";display:block;height:6px}
.hoy{position:relative;color:#FFFFFF}.hoy svg{position:absolute;left:50%;top:50%;width:42px;height:42px;margin:-20px 0 0 -21px;animation:late 2.4s ease-in-out infinite}.hoy b{position:relative}
.almanaque .boton{margin-top:14px;padding:0 20px}
.sobres{position:relative;display:block;width:310px;max-width:100%;height:352px;margin:8px 0 0;padding:0;border:0;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent}
.sobre{position:absolute;display:block;perspective:700px;filter:drop-shadow(0 7px 9px rgba(47,58,28,.28));transition:transform .5s cubic-bezier(.2,.8,.3,1)}
.sobre img{display:block;width:100%;height:auto}.sobre .solapa{position:absolute;left:0;top:0;transform-origin:50% 0;filter:drop-shadow(0 2px 2px rgba(47,58,28,.35));transition:transform .6s cubic-bezier(.4,0,.3,1)}
.s1{width:134px;left:52px;top:24px;transform:rotate(-21deg)}.s2{width:104px;left:178px;top:58px;transform:rotate(24deg)}
.sobres.abre .solapa{transform:rotateX(168deg)}.sobres.abre .s1{transform:rotate(-14deg) translateY(-8px)}.sobres.abre .s2{transform:rotate(17deg) translateY(-8px)}
.brillo{position:absolute;height:auto;animation:brilla 2.6s ease-in-out infinite}.b1{width:20px;left:26px;top:150px}.b2{width:17px;right:44px;top:24px;animation-delay:.9s}.b3{width:14px;right:4px;top:236px;animation-delay:1.7s}
@keyframes brilla{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:1;transform:scale(1.1)}}
.toca{position:absolute;left:0;right:0;bottom:0;font-size:21px;font-weight:600;color:#46582F}
.ventana{position:fixed;inset:0;z-index:70;display:flex;justify-content:center;background:rgba(35,44,22,.62);animation:fundido .3s ease both;overflow-y:auto;overscroll-behavior:contain}
.hoja{position:relative;width:100%;max-width:480px;height:max-content;min-height:100%;box-sizing:border-box;padding:0 22px min(74vw,356px);display:flex;flex-direction:column;gap:16px;text-align:center;background:#FEF2E6 url(/a/regalo/fondo.webp) 50% 100%/100% auto no-repeat;outline:0;animation:hojaSube .55s cubic-bezier(.2,.8,.2,1) both}
@keyframes hojaSube{from{transform:translateY(60px)}to{transform:none}}
.cierra{position:sticky;top:0;z-index:2;display:flex;justify-content:flex-end;height:0}.cierra button{width:46px;height:46px;margin:12px -8px 0 0;flex-shrink:0;border:1px solid #B9CD97;border-radius:50%;background:#FFFFFF;color:#2F3A22;font:600 18px/1 Arial,sans-serif;cursor:pointer;box-shadow:0 3px 9px rgba(47,58,28,.22)}
.hoja>.titulo{margin-top:26px}
.deseos{width:100%;box-sizing:border-box;display:flex;flex-direction:column;align-items:stretch;gap:16px;padding:26px 20px;text-align:left;border-radius:14px;background:#FCF7F2;border:1px solid #E3BFBD;outline:1.5px dashed #C98F93;outline-offset:-6px;box-shadow:0 3px 10px rgba(47,58,28,.12)}
.deseos label span{display:block;margin:0 0 6px;font-size:18px;font-weight:600;color:#3F5226}
.deseos input,.deseos textarea{display:block;width:100%;box-sizing:border-box;padding:12px 14px;border:1px solid #8FA66B;border-radius:10px;background:#FFFFFF;color:#2F3A22;font-size:19px;line-height:1.4;resize:vertical}
.deseos ::placeholder{color:#69744F;opacity:1}
.lejos,.lejos *{animation-play-state:paused!important}
@media (prefers-reduced-motion:reduce){.brillo,.hoy svg,.latir{animation:none}.solapa,.sobre{transition:none!important}.ventana,.hoja{animation:none}}
.crono{position:relative;padding:56px 14px 20px;display:flex;flex-direction:column;align-items:center;text-align:center}
.lema{margin:2px 0 0;font-style:italic;font-size:17px;color:#5C6649}
.crono ol{width:100%;position:relative;margin:0;padding:104px 0 74px;list-style:none}
.hito{position:relative;height:114px}.hito:last-child{height:0}
.hito .linea{position:absolute;left:50%;top:0;width:3px;height:100%;margin-left:-1.5px;background:#D6AE6B;transform:scaleY(0);transform-origin:0 0;transition:transform .9s ease-out .35s}
.hito .rama{position:absolute;top:-1.5px;width:44px;height:3px;background:#D6AE6B;transform:scaleX(0);transition:transform .45s ease-out .3s}
.hito.izq .rama{right:50%;transform-origin:100% 0}.hito.der .rama{left:50%;transform-origin:0 0}
.hito .cora{position:absolute;left:50%;top:-12px;margin-left:-15px;transform:scale(0);z-index:1}
.hito.vis .linea,.hito.vis .rama{transform:none}
.hito.vis .cora{animation:brota .6s cubic-bezier(.3,1.5,.5,1) .1s both,late 2.4s ease-in-out 1.2s infinite}
@keyframes brota{from{transform:scale(0)}to{transform:scale(1)}}
@keyframes late{0%,30%,100%{transform:scale(1)}10%{transform:scale(1.18)}20%{transform:scale(1.03)}}
.acto{position:absolute;top:18px;width:calc(50% - 48px);display:flex;flex-direction:column;align-items:center;text-align:center;opacity:0;transition:opacity .7s ease .3s,transform .8s cubic-bezier(.2,.7,.2,1) .3s}
.izq .acto{left:4px;transform:translateX(-26px)}.der .acto{right:4px;transform:translateX(26px)}
.hito.vis .acto{opacity:1;transform:none}
.acto strong{font-size:25px;font-weight:700;line-height:1.15;color:#2F3A22;white-space:nowrap}
.acto em{font-size:20px;line-height:1.15;color:#46523A}
.ico{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%)}
.ico img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.vis .c-iglesia{transform-origin:50% 100%;animation:campana 4s ease-in-out 1s infinite}
@keyframes campana{0%,60%,100%{transform:none}10%,30%{transform:rotate(-2.4deg)}20%,40%{transform:rotate(2.4deg)}}
.vis .c-sobre-corazon{transform-origin:50% 43%;animation:sube 2.4s ease-in-out 1s infinite}
@keyframes sube{0%,100%{transform:scale(.88)}50%{transform:scale(1.14)}}
.vis .c-pareja{transform-origin:62% 100%;animation:baila 3.6s ease-in-out 1s infinite}
@keyframes baila{0%,100%{transform:rotate(-3.5deg)}50%{transform:rotate(3.5deg)}}
.vis .c-copa-izq,.vis .c-vino-izq{transform-origin:14% 100%;animation:choca-i 2.8s ease-in-out .8s infinite both}
.vis .c-copa-der,.vis .c-vino-der{transform-origin:86% 100%;animation:choca-d 2.8s ease-in-out .8s infinite both}
@keyframes choca-i{0%,60%,100%{transform:rotate(-7deg)}22%,34%{transform:none}}
@keyframes choca-d{0%,60%,100%{transform:rotate(7deg)}22%,34%{transform:none}}
.vis .c-chispas{transform-origin:50% 18%;animation:chispa 2.8s ease-out .8s infinite both}
@keyframes chispa{0%,20%{opacity:0;transform:scale(.4)}32%{opacity:1;transform:scale(1.08)}55%{opacity:1;transform:scale(1.12)}75%,100%{opacity:0;transform:scale(1.2)}}
.vis .c-tenedor{animation:cub-i 3s ease-in-out .9s infinite}.vis .c-cuchillo{animation:cub-d 3s ease-in-out .9s infinite}
@keyframes cub-i{0%,100%{transform:none}50%{transform:translate(-3px,-5px) rotate(-4deg)}}
@keyframes cub-d{0%,100%{transform:translate(0,-4px)}50%{transform:translate(3px,3px) rotate(4deg)}}
.vis .c-microfono{transform-origin:22% 95%;animation:baila 1.9s ease-in-out .9s infinite}
.vis .c-nota-1,.vis .c-nota-2,.vis .c-nota-3{animation:nota 2.6s ease-in-out .9s infinite both}.vis .c-nota-2{animation-delay:1.5s}.vis .c-nota-3{animation-delay:2.1s}
@keyframes nota{0%{opacity:0;transform:translateY(9px)}30%,70%{opacity:1}100%{opacity:0;transform:translateY(-13px)}}
.vis .c-auto{transform-origin:50% 60%;animation:llega 1.3s cubic-bezier(.2,.8,.3,1) .4s both,rueda 1.1s ease-in-out 1.8s infinite}
@keyframes llega{from{transform:scale(1.5) translateY(16px);opacity:0}to{transform:none;opacity:1}}
@keyframes rueda{0%,100%{transform:none}25%{transform:translateY(-1.6px) rotate(-1.2deg)}75%{transform:translateY(-1.2px) rotate(1.2deg)}}
.arco,.solo18{position:relative;margin:64px 24px 0;display:flex;flex-direction:column;align-items:center;text-align:center;background:#FBF3F0;border:1px solid #DDAFB0}
.arco{padding:58px 20px 34px;border-radius:170px 170px 12px 12px;outline:1px solid #DDAFB0;outline-offset:-7px}
.solo18{margin:44px 24px 48px;padding:32px 22px 30px;border-radius:14px;outline:1.5px dashed #C98F93;outline-offset:-7px;box-shadow:0 3px 10px rgba(47,58,28,.12)}
.arco p:not(.titulo),.solo18 p:not(.titulo){margin:10px 0 0;max-width:300px;font-size:20px;line-height:1.45;color:#3F4A30;text-wrap:pretty}
.arco h3{margin:26px 0 0;font-family:Cinzel,serif;font-size:13px;font-weight:600;letter-spacing:2px;color:#4A5E33}
.trajes{display:flex;align-items:flex-end;justify-content:center;gap:clamp(8px,calc(18vw - 44px),34px);margin:22px 0 6px}
.trajes svg{overflow:visible}.trajes .rev-izq svg{animation:porte 5s ease-in-out infinite alternate;transform-origin:50% 0}.trajes .rev-der svg{animation:porte 4.2s ease-in-out infinite alternate-reverse;transform-origin:50% 0}
@keyframes porte{from{transform:rotate(-1.8deg)}to{transform:rotate(1.8deg)}}
.trajes span{display:block;margin-top:8px;font-size:18px;font-style:italic;color:#46523A}
.colores{display:grid;grid-template-columns:repeat(3,1fr);gap:16px 26px;margin:16px 0 0;padding:0;list-style:none;font-size:17px;color:#46523A}
.colores span{display:block;width:46px;height:46px;margin:0 auto 5px;border-radius:50%;border:3px solid #FFFFFF;box-shadow:0 0 0 1px #C98F93,0 3px 7px rgba(47,58,28,.28)}
.sello18{position:relative;width:112px;height:112px;margin-bottom:14px}
.sello18 svg{position:absolute;inset:0;animation:gira 40s linear infinite}@keyframes gira{to{transform:rotate(360deg)}}
.sello18 b{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Cinzel,serif;font-size:35px;font-weight:600;color:#36422A}
@media (prefers-reduced-motion:reduce){.trajes svg,.sello18 svg{animation:none!important}.crono *{animation:none!important;transition:none!important}.hito .linea,.hito .rama,.hito .cora,.acto{transform:none!important;opacity:1}}
</style>
</head>''')

cola = cola.replace('/mi-boda-1/', '/')
html = cab + '<template id="dc">' + cuerpo + '</template>' + cola
for mal in ('Marcos', 'Meliza', 'mi-boda-1', '[[', 'Olivos'):
    assert mal not in html, mal
open(os.path.join(RAIZ, 'web', 'index.html'), 'w', encoding='utf8', newline='\n').write(html)
print('web/index.html', len(html) // 1024, 'KB')
