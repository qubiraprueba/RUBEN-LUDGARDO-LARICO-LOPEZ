"""Prepara los iconos del cronograma (web/a/crono/) a partir de las imágenes del cliente.

Uso: python herramientas/preparar_iconos.py CARPETA   (con 22.png … 28.png = iconos)
Cada icono se separa en capas del mismo tamaño para poder mover sus partes.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ORIGEN = sys.argv[1]
SALIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'a', 'crono')
OLIVA, ORO, ROSA = (54, 66, 42), (196, 155, 88), (184, 104, 112)
os.makedirs(SALIDA, exist_ok=True)


def icono(num, capas):
    """capas: {nombre: (color, función(cx, cy, caja) -> bool)}; cada trazo va a la primera capa que lo acepte."""
    al = np.array(Image.open(os.path.join(ORIGEN, f'{num}.png')).convert('RGBA'))[..., 3]
    ys, xs = np.where(al > 100)
    x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
    marcas, _ = ndimage.label(al > 40)
    cajas = ndimage.find_objects(marcas)
    quedan = np.ones(al.shape, bool)
    # los bordes suaves van con el trazo más cercano
    cerca = ndimage.distance_transform_edt(marcas == 0, return_distances=False, return_indices=True)
    dueno = marcas[tuple(cerca)]
    for nombre, (color, acepta) in capas.items():
        if acepta == 'izq' or acepta == 'der':
            col = np.arange(al.shape[1])[None, :]
            m = quedan & ((col < 625) if acepta == 'izq' else (col >= 625))
        else:
            ids = [k + 1 for k, s in enumerate(cajas) if acepta(s[1].start, s[0].start, s[1].stop, s[0].stop)]
            m = quedan & np.isin(dueno, ids)
        quedan &= ~m
        img = np.zeros(al.shape + (4,), np.uint8)
        img[..., :3] = color
        img[..., 3] = np.where(m, al, 0)
        im = Image.fromarray(img).crop((x0, y0, x1, y1))
        im.thumbnail((330, 330), Image.LANCZOS)
        im.save(os.path.join(SALIDA, nombre + '.webp'), quality=90, method=6)
        print(nombre, im.size)


todo = lambda *c: True
icono(22, {'pareja': (OLIVA, todo)})
icono(23, {'iglesia': (OLIVA, todo)})
icono(24, {'chispas': (ORO, lambda a, b, c, d: d < 285),
           'vino-izq': (ORO, lambda a, b, c, d: b > 430 and d < 700 and c < 625),
           'vino-der': (ORO, lambda a, b, c, d: b > 430 and d < 700 and a > 625),
           'copa-izq': (OLIVA, 'izq'), 'copa-der': (OLIVA, 'der')})
icono(25, {'auto': (OLIVA, todo)})
icono(26, {'nota-1': (ORO, lambda a, b, c, d: a < 430 and d < 430),
           'nota-2': (ORO, lambda a, b, c, d: a < 260 and c < 460),
           'nota-3': (ORO, lambda a, b, c, d: a > 755 and b > 690),
           'microfono': (OLIVA, todo)})
icono(27, {'sobre-corazon': (ROSA, lambda a, b, c, d: a > 470 and c < 780), 'sobre': (OLIVA, todo)})
icono(28, {'tenedor': (OLIVA, lambda a, b, c, d: c < 360), 'cuchillo': (OLIVA, lambda a, b, c, d: a > 940), 'plato': (OLIVA, todo)})
