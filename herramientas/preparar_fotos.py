"""Recorta y optimiza las fotos del cliente → web/a/. Uso: python preparar_fotos.py <carpeta con 1.webp … 17.webp>"""
import os
import sys
import qrcode
from PIL import Image

ORIGEN = sys.argv[1]
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'a')


def abre(n):
    return Image.open(os.path.join(ORIGEN, f'{n}.webp')).convert('RGB')


def guarda(im, nombre, ancho=900):
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    im.save(os.path.join(A, nombre), quality=84, optimize=True, progressive=True)
    print(nombre, im.size)


# (foto, recorte, archivo). Los marcos pequeños son óvalos casi cuadrados; el grande es 4:5.
RECORTES = [
    (7, (258, 196, 852, 1198), 'portada.jpg'),
    (15, (150, 330, 1000, 1390), 'retrato-1.jpg'),
    (9, (240, 420, 920, 1268), 'retrato-2.jpg'),
    (16, (130, 560, 800, 1330), 'iglesia-1.jpg'),
    (11, (330, 480, 1040, 1290), 'iglesia-2.jpg'),
    (13, (400, 0, 1010, 700), 'si-1.jpg'),
    (14, (500, 290, 820, 657), 'si-2.jpg'),
    (8, (250, 600, 690, 1105), 'vals-1.jpg'),
    (10, (380, 262, 1260, 1272), 'vals-2.jpg'),
    (12, (380, 410, 920, 1030), 'fiesta-1.jpg'),
    (17, (0, 180, 1500, 1130), 'todos.jpg'),
    (1, (90, 10, 990, 700), 'iglesia-san-antonio.jpg'),
    (2, (0, 443, 995, 1300), 'inka-palace.jpg'),
]
for n, caja, nombre in RECORTES:
    guarda(abre(n).crop(caja), nombre, 1200 if nombre == 'todos.jpg' else 900)

# Vista previa de WhatsApp (1200×630): foto horizontal del jardín, sin la marca de agua inferior.
guarda(abre(14).crop((300, 235, 1110, 660)).resize((1200, 630), Image.LANCZOS), 'portada-og.jpg', 1200)

# QR nítidos, generados con el mismo contenido que los que mandó el cliente (se verificó leyéndolos).
QR = {
    'qr-bcp.png': 'Bank: Bcp\nName: Rubén Larico Lopez \nAccount: 21599082375002\nCountry: Perú ',
    'qr-yape.png': '0002010102113944sTW/HQPRJTHLqrny9GVGcW/nTT0Mm/R209TB+az/HdQ=5204561153036045802PE5906YAPERO6004Lima6304A01F',
}
for nombre, dato in QR.items():
    q = qrcode.QRCode(border=3, box_size=14, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(dato)
    q.make(fit=True)
    q.make_image(fill_color='#5B1A7A' if 'yape' in nombre else '#2F3A22', back_color='white').save(os.path.join(A, nombre))
