"""Recorta y aligera las imágenes de los sobres de regalo → web/a/regalo/.
Uso: python herramientas/preparar_sobres.py CARPETA  (con solapa, sobre-1, sobre-2, brillo y fondo)."""
import glob
import os
import sys
from PIL import Image

SAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'a', 'regalo')
os.makedirs(SAL, exist_ok=True)
for nombre, ancho in (('solapa', 420), ('sobre-1', 420), ('sobre-2', 420), ('brillo', 64), ('fondo', 960)):
    im = Image.open(glob.glob(os.path.join(sys.argv[1], nombre + '.*'))[0])
    if nombre != 'fondo':
        im = im.convert('RGBA')
        im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox())
    else:
        im = im.crop((0, 330, im.width, im.height))  # sin las hojas de arriba, que quedarían cortadas
    im = im.resize((ancho, round(ancho * im.height / im.width)), Image.LANCZOS)
    im.save(os.path.join(SAL, nombre + '.webp'), quality=86, method=6)
    print(nombre, im.size)
