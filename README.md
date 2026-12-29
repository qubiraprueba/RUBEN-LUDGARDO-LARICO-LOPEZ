# Bodas de Papel · Rubén & Regina

Invitación digital, 10 de enero de 2027. Diseño bordado de `MI_BODA_1` en verde oliva y palo rosa.

- `web/` es la página que se publica. `web/index.html` se genera: no editarlo a mano.
- Textos: `herramientas/secciones.html` y `herramientas/armar.py` → ejecutar `python herramientas/armar.py` (necesita `../MI_BODA_1`).
- Cuenta BCP, Yape y confirmación: `web/logica.js`. Horario del cronograma: lista `CRONOGRAMA` en `herramientas/armar.py`.
- Iconos del cronograma: `python herramientas/preparar_iconos.py CARPETA`.
- Música: `web/a/perfect-completa.m4a` (completa, 4:24, suena una vez).
- Vista previa: `python herramientas/servidor_local.py` → http://localhost:8941/i/1 (invitados de prueba).

## Conectar el Excel (una sola vez)
1. La página ya está en https://ruben-y-regina.qubirasac.software (es el valor de `SITIO` en el script).
2. En la hoja INVITACIONES: Extensiones → Apps Script. Pegar `google/apps-script.gs`.
3. Ejecutar `prepararHoja` y aceptar los permisos: crea RESUMEN, INVITADOS, PENDIENTES y LIBRO DE VISITAS.
4. Implementar → Nueva implementación → Aplicación web · Ejecutar como: Yo · Acceso: Cualquier persona.
5. Pegar la URL `/exec` en `CONFIG.api` de `web/logica.js` y volver a publicar.
6. Escribir en INVITADOS solo Nombre, Adicionales y Celular. El enlace y el botón de WhatsApp salen solos.

La hoja puede quedar en privado: la página nunca la lee directamente.

Cada invitado responde una sola vez (asistencia y regalo). Para dejarlo responder de nuevo, borra su celda de Confirmación o de Regalo en INVITADOS.
Si cambia `google/apps-script.gs`: pegarlo y publicarlo en Implementar → Administrar implementaciones → editar → Nueva versión (la URL no cambia).
