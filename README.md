# Bodas de Papel · Rubén & Regina

Invitación digital, 10 de enero de 2027. Diseño bordado de `MI_BODA_1` en verde oliva y palo rosa.

- `web/` es la página que se publica. `web/index.html` se genera: no editarlo a mano.
- Textos: `herramientas/secciones.html` y `herramientas/armar.py` → ejecutar `python herramientas/armar.py` (necesita `../MI_BODA_1`).
- Horario, cuenta BCP, Yape y confirmación: `web/logica.js`.
- Música: reemplazar `web/a/musica.mp3` con la canción del cliente.
- Vista previa: `python herramientas/servidor_local.py` → http://localhost:8941/i/1 (invitados de prueba).

## Conectar el Excel (una sola vez)
1. Publicar en Vercel y copiar la dirección.
2. En la hoja INVITACIONES: Extensiones → Apps Script. Pegar `google/apps-script.gs` y poner la dirección en `SITIO`.
3. Ejecutar `prepararHoja` y aceptar los permisos: crea RESUMEN, Hoja 1 y PENDIENTES.
4. Implementar → Nueva implementación → Aplicación web · Ejecutar como: Yo · Acceso: Cualquier persona.
5. Pegar la URL `/exec` en `CONFIG.api` de `web/logica.js` y volver a publicar.
6. Escribir en Hoja 1 solo Nombre, Adicionales y Celular. El enlace y el botón de WhatsApp salen solos.

La hoja puede quedar en privado: la página nunca la lee directamente.
