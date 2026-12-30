// Bodas de Papel · Rubén & Regina — conecta la invitación con la hoja INVITACIONES.
// 1) En la hoja: Extensiones → Apps Script. Borra lo que haya, pega TODO este archivo y guarda.
// 2) Elige la función "prepararHoja" y pulsa Ejecutar (Google pedirá permiso): arma RESUMEN, INVITADOS, PENDIENTES y LIBRO DE VISITAS.
// 3) Implementar → Nueva implementación → Aplicación web · Ejecutar como: Yo · Acceso: Cualquier persona.
// 4) Copia la URL que termina en /exec y pégala en web/logica.js (CONFIG.api).
// Si la dirección de la página cambia, corrige SITIO y vuelve a ejecutar prepararHoja (no borra invitados ni respuestas).
// El script se pega dentro de la propia hoja, así que no hace falta escribir aquí su identificador.
var SITIO = 'https://ruben-y-regina.qubirasac.software';
var FILAS = 200; // cuántas invitaciones caben

var COL = { id: 1, nombre: 2, adicionales: 3, total: 4, modalidad: 5, confirmacion: 6, observaciones: 7, celular: 8,
  regalo: 9, respondio: 10, invitados: 11, regaloEl: 12, abrio: 13, ultima: 14, enlace: 15, whatsapp: 16 };
var TITULOS = ['N.º', 'Nombre', 'Adicionales', 'Total de personas', 'Modalidad', 'Confirmación', 'Observaciones', 'Celular',
  'Regalo', 'Respondió', 'Total de invitados', 'Regalo elegido el', 'Abrió la invitación', 'Última visualización', 'Enlace', 'WhatsApp'];
var REGALOS = ['', 'Depósito BCP', 'Yape', 'Lluvia de sobres'];

// ---------- lo que usa la página ----------
function doGet(e) {
  var fila = buscar(e && e.parameter && e.parameter.id);
  if (!fila) return json({ ok: false, error: 'no encontrado' });
  // Solo se entrega lo necesario: nunca el celular ni las observaciones.
  var v = fila.valores;
  return json({ ok: true, id: String(v[COL.id - 1]), nombre: String(v[COL.nombre - 1]).trim(), total: totalDe(v),
    confirmacion: String(v[COL.confirmacion - 1]), regalo: String(v[COL.regalo - 1]) });
}

function doPost(e) {
  var datos;
  try { datos = JSON.parse(e.postData.contents); } catch (err) { return json({ ok: false, error: 'datos' }); }
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return json({ ok: false, error: 'ocupado' });
  try { return json(guardar(datos)); } finally { lock.releaseLock(); }
}

function json(x) { return ContentService.createTextOutput(JSON.stringify(x)).setMimeType(ContentService.MimeType.JSON); }

function hojaInvitados() {
  var hojas = SpreadsheetApp.getActiveSpreadsheet().getSheets();
  for (var i = 0; i < hojas.length; i++) if (hojas[i].getSheetId() === 0) return hojas[i];
  throw new Error('No se encontró la hoja INVITADOS');
}

function buscar(id) {
  id = String(id == null ? '' : id).trim();
  if (!id) return null;
  var hoja = hojaInvitados();
  if (hoja.getLastRow() < 2) return null;
  var valores = hoja.getRange(2, 1, hoja.getLastRow() - 1, TITULOS.length).getValues();
  for (var i = 0; i < valores.length; i++) {
    if (String(valores[i][0]).trim() === id && String(valores[i][1]).trim()) return { hoja: hoja, n: i + 2, valores: valores[i] };
  }
  return null;
}

function totalDe(v) { return Math.max(1, Number(v[COL.total - 1]) || 1 + (Number(v[COL.adicionales - 1]) || 0)); }

// Cada invitado responde una sola vez. Para dejarlo responder de nuevo, borra su celda de Confirmación (o de Regalo) en INVITADOS.
function yaRespondio(v) { return /^\s*(confirmad|no\b)/i.test(String(v[COL.confirmacion - 1])); }

function guardar(d) {
  var fila = buscar(d.id);
  if (!fila) return { ok: false, error: 'no encontrado' };
  var pon = function (c, x) { fila.hoja.getRange(fila.n, c).setValue(x); };
  var ahora = new Date();
  if (d.tipo === 'apertura') {
    if (!fila.valores[COL.abrio - 1]) pon(COL.abrio, ahora);
    pon(COL.ultima, ahora);
    return { ok: true };
  }
  if (d.tipo === 'regalo') {
    var regalo = String(d.regalo || '');
    if (!regalo || REGALOS.indexOf(regalo) < 0) return { ok: false, error: 'regalo' };
    var anterior = String(fila.valores[COL.regalo - 1]).trim();
    if (anterior) return { ok: false, error: 'ya respondido', regalo: anterior };
    pon(COL.regalo, regalo);
    pon(COL.regaloEl, ahora);
    return { ok: true, regalo: regalo };
  }
  if (d.tipo === 'respuesta') {
    if (yaRespondio(fila.valores)) return { ok: false, error: 'ya respondido', confirmacion: String(fila.valores[COL.confirmacion - 1]) };
    var n = Math.min(totalDe(fila.valores), Math.max(1, Math.floor(Number(d.personas)) || 1)); // nunca más lugares que los asignados
    pon(COL.confirmacion, d.asiste === true ? 'Confirmado – ' + n + (n === 1 ? ' persona' : ' personas') : 'No asistirá');
    pon(COL.respondio, ahora);
    return { ok: true };
  }
  if (d.tipo === 'deseo') {
    var nombre = String(d.nombre || '').trim().slice(0, 80), deseo = String(d.deseo || '').trim().slice(0, 600);
    if (!nombre || !deseo) return { ok: false, error: 'datos' };
    var libro = hojaDeseos(), id = String(fila.valores[0]), n = libro.getLastRow();
    var previos = n > 1 ? libro.getRange(2, 2, n - 1, 1).getValues().filter(function (x) { return String(x[0]) === id; }).length : 0;
    if (previos >= 10) return { ok: false, error: 'limite' };
    // El apóstrofo hace que la hoja lo guarde siempre como texto, nunca como fórmula.
    libro.getRange(n + 1, 1, 1, 5).setValues([[ahora, fila.valores[0], "'" + String(fila.valores[COL.nombre - 1]).trim(), "'" + nombre, "'" + deseo]]);
    return { ok: true };
  }
  return { ok: false, error: 'tipo' };
}

function hojaDeseos() {
  var libro = SpreadsheetApp.getActiveSpreadsheet();
  var h = libro.getSheetByName('LIBRO DE VISITAS');
  if (h) return h;
  h = libro.insertSheet('LIBRO DE VISITAS', libro.getNumSheets());
  h.getRange(1, 1, 1, 5).setValues([['Fecha', 'N.º', 'Invitación', 'Nombre', 'Deseos']]).setBackground('#1F2A44').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');
  h.setFrozenRows(1);
  [130, 45, 220, 220, 560].forEach(function (a, k) { h.setColumnWidth(k + 1, a); });
  h.getRange(2, 1, h.getMaxRows() - 1, 5).setVerticalAlignment('middle').setWrap(true);
  h.getRange(2, 1, h.getMaxRows() - 1, 1).setNumberFormat('dd/mm/yyyy hh:mm').setHorizontalAlignment('center');
  h.getRange(2, 2, h.getMaxRows() - 1, 1).setHorizontalAlignment('center');
  return h;
}

// ---------- arma la hoja (se puede ejecutar las veces que haga falta) ----------
function prepararHoja() {
  var libro = SpreadsheetApp.getActiveSpreadsheet();
  libro.setSpreadsheetTimeZone('America/Lima');
  armarInvitados(hojaInvitados());
  armarPendientes(libro.getSheetByName('PENDIENTES') || libro.insertSheet('PENDIENTES'));
  hojaDeseos();
  var resumen = libro.getSheetByName('RESUMEN') || libro.insertSheet('RESUMEN', 0);
  armarResumen(resumen);
  libro.setActiveSheet(resumen);
}

function armarInvitados(h) {
  var fin = FILAS + 1;
  var actual = String(h.getRange(1, 1).getValue()).trim();
  if (h.getLastRow() > 0 && actual !== TITULOS[0]) throw new Error('La hoja INVITADOS ya tiene otros datos: vacíala antes de continuar.');
  h.setName('INVITADOS');
  if (h.getMaxRows() < fin) h.insertRowsAfter(h.getMaxRows(), fin - h.getMaxRows());
  h.getRange(1, 1, 1, TITULOS.length).setValues([TITULOS]).setBackground('#1F2A44').setFontColor('#FFFFFF').setFontWeight('bold')
    .setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true);
  h.setRowHeight(1, 42);
  h.setFrozenRows(1); h.setFrozenColumns(2);
  if (actual !== TITULOS[0]) { // solo la primera vez: numeración y modalidad
    var ini = [];
    for (var i = 1; i <= FILAS; i++) ini.push([i]);
    h.getRange(2, COL.id, FILAS, 1).setValues(ini);
    h.getRange(2, COL.modalidad, FILAS, 1).setValue('Virtual');
    h.getRange(2, COL.total, FILAS, 1).setFormula('=IF(B2="";;1+N(C2))');
  }
  h.getRange(2, COL.invitados, FILAS, 1).setFormula('=IF(LEFT(F2;10)="Confirmado";VALUE(REGEXEXTRACT(F2;"[0-9]+"));)');
  h.getRange(2, COL.enlace, FILAS, 1).setFormula('=IF(B2="";;"' + SITIO + '/i/"&A2)');
  h.getRange(2, COL.whatsapp, FILAS, 1).setFormula('=IF(B2="";;HYPERLINK("https://api.whatsapp.com/send?phone="&IF(LEN(H2)=9;"51";"")&H2&"&text="&ENCODEURL(' +
    '"¡Hola, "&TRIM(B2)&"! Con mucho cariño te invitamos a celebrar nuestro aniversario, Bodas de Papel, este domingo 10 de enero. ' +
    'Abre tu invitación personal y confirma tu asistencia aquí: "&O2&" Por favor responde hasta el 5 de enero. Con amor, Rubén y Regina");"Enviar WhatsApp"))');
  h.getRange(2, COL.respondio, FILAS, 1).setNumberFormat('dd/mm/yyyy hh:mm');
  h.getRange(2, COL.regaloEl, FILAS, 3).setNumberFormat('dd/mm/yyyy hh:mm');
  h.getRange(2, COL.celular, FILAS, 1).setNumberFormat('0');
  h.getRange(2, COL.modalidad, FILAS, 1).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(['Virtual', 'Física'], true).build());
  h.getRange(2, 1, FILAS, TITULOS.length).setVerticalAlignment('middle');
  [COL.id, COL.adicionales, COL.total, COL.modalidad, COL.confirmacion, COL.invitados].forEach(function (c) { h.getRange(2, c, FILAS, 1).setHorizontalAlignment('center'); });
  [45, 220, 90, 80, 80, 175, 200, 105, 130, 125, 80, 125, 130, 130, 260, 120].forEach(function (a, k) { h.setColumnWidth(k + 1, a); });
  if (!h.getBandings().length) h.getRange(2, 1, FILAS, TITULOS.length).applyRowBanding(SpreadsheetApp.BandingTheme.LIGHT_GREY, false, false);
  var f = h.getRange(2, COL.confirmacion, FILAS, 1);
  var regla = function (texto, fondo, letra) { return SpreadsheetApp.newConditionalFormatRule().whenTextStartsWith(texto).setBackground(fondo).setFontColor(letra).setBold(true).setRanges([f]).build(); };
  h.setConditionalFormatRules([regla('Confirmado', '#4285F4', '#FFFFFF'), regla('No', '#F4C7C3', '#C62828')]);
}

function armarPendientes(h) {
  h.clear();
  h.getRange('A1').setFormula('=FILTER(\'INVITADOS\'!A:P;(\'INVITADOS\'!F:F="Confirmación")+((\'INVITADOS\'!B:B<>"")*NOT(REGEXMATCH(\'INVITADOS\'!F:F&"";"(?i)^\\s*confirm"))))');
  h.getRange(1, 1, 1, TITULOS.length).setBackground('#1F2A44').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center').setWrap(true);
  h.setFrozenRows(1);
  h.getRange(2, COL.respondio, FILAS, 1).setNumberFormat('dd/mm/yyyy hh:mm');
  h.getRange(2, COL.regaloEl, FILAS, 3).setNumberFormat('dd/mm/yyyy hh:mm');
  [45, 220, 90, 80, 80, 150, 200, 105, 130, 125, 80, 125, 130, 130, 260, 120].forEach(function (a, k) { h.setColumnWidth(k + 1, a); });
}

function armarResumen(h) {
  var z = function (c) { return "'INVITADOS'!" + c + '2:' + c + (FILAS + 1); };
  var barra = function (n, color, celda) { h.getRange(celda).setFormula('=IFERROR(REPT("█";ROUND(12*' + n + '/$D$15));"")').setFontColor(color); };
  h.getRange(1, 1, h.getMaxRows(), h.getMaxColumns()).breakApart();
  h.clear();
  h.setHiddenGridlines(true);
  h.setColumnWidth(1, 20);
  for (var c = 2; c <= 13; c++) h.setColumnWidth(c, 98);
  h.setColumnWidth(2, 220); h.setColumnWidth(4, 150); h.setColumnWidth(9, 220); h.setColumnWidth(11, 150);
  h.getRange('A1:M32').setFontFamily('Arial').setFontColor('#333333').setVerticalAlignment('middle');
  h.getRange('B1:M1').merge().setValue('BODAS DE PAPEL · RUBÉN & REGINA · INVITADOS').setFontSize(18).setFontWeight('bold').setFontColor('#FFFFFF').setBackground('#56663D');
  h.getRange('B2:M2').merge().setFormula('="Datos en vivo desde INVITADOS · Actualizado: "&TEXT(NOW();"dd/mm/yyyy hh:mm")').setFontSize(9).setFontColor('#E6EBD6').setBackground('#56663D');
  h.setRowHeight(1, 36);
  var tarjetas = [
    ['B', 'C', 'INVITACIONES', '=COUNTA(' + z('B') + ')', '="registradas en la lista"', '#E8EDF7', '#1F3864'],
    ['D', 'E', 'PERSONAS INVITADAS', '=SUM(' + z('D') + ')', '="incluye "&SUM(' + z('C') + ')&" acompañantes"', '#F0EAF8', '#5B3C88'],
    ['F', 'G', 'CONFIRMADOS', '=COUNTIF(' + z('F') + ';"Confirmado*")', '=SUM(' + z('K') + ')&" personas confirmadas"', '#E6F4EA', '#2E7D32'],
    ['H', 'I', 'PENDIENTES', '=B5-F5-J5', '=(D5-SUMIF(' + z('F') + ';"Confirmado*";' + z('D') + ')-SUMIF(' + z('F') + ';"No*";' + z('D') + '))&" personas por confirmar"', '#FFF4E0', '#B26A00'],
    ['J', 'K', 'NO ASISTIRÁN', '=COUNTIF(' + z('F') + ';"No*")', '=SUMIF(' + z('F') + ';"No*";' + z('D') + ')&" personas"', '#FDECEC', '#C62828'],
    ['L', 'M', 'TASA DE RESPUESTA', '=TEXT(IFERROR((F5+J5)/B5;0);"0%")', '="invitaciones respondidas"', '#E0F2F1', '#00695C']
  ];
  tarjetas.forEach(function (t) {
    h.getRange(t[0] + '4:' + t[1] + '4').merge().setValue(t[2]).setFontSize(9).setFontWeight('bold').setFontColor(t[6]);
    h.getRange(t[0] + '5:' + t[1] + '5').merge().setFormula(t[3]).setFontSize(26).setFontWeight('bold').setFontColor(t[6]);
    h.getRange(t[0] + '6:' + t[1] + '6').merge().setFormula(t[4]).setFontSize(9).setFontColor('#5F6B7A');
    h.getRange(t[0] + '4:' + t[1] + '6').setBackground(t[5]).setHorizontalAlignment('center');
    h.getRange(t[0] + '4:' + t[1] + '4').setBorder(true, null, null, null, null, null, t[6], SpreadsheetApp.BorderStyle.SOLID_MEDIUM);
  });
  h.setRowHeight(5, 44);
  h.getRange('B8:D8').merge().setValue('Avance de respuestas').setFontWeight('bold').setFontSize(11);
  h.getRange('E8:K8').merge().setFormula('=IFERROR(REPT("█";ROUND(50*(F5+J5)/B5));"")').setFontColor('#56663D').setHorizontalAlignment('left').setFontSize(9);
  h.getRange('L8:M8').merge().setFormula('=(F5+J5)&" de "&B5&" respondieron"').setHorizontalAlignment('right').setFontWeight('bold');
  var titulo = function (r, t) { h.getRange(r).merge().setValue(t).setFontWeight('bold').setFontSize(11).setFontColor('#1F2A44'); };
  var cabecera = function (r) { h.getRange(r).setBackground('#EEF1F6').setFontWeight('bold').setFontSize(9).setFontColor('#1F2A44'); };
  titulo('B10:G10', 'ESTADO DE CONFIRMACIÓN');
  h.getRange('B11:G11').setValues([['Estado', '', 'Invitaciones', 'Personas', '%', 'Distribución']]); cabecera('B11:G11');
  [['● Confirmados', '=F5', '=SUM(' + z('K') + ')', '#2E7D32'], ['● Pendientes', '=H5', '=D5-SUMIF(' + z('F') + ';"Confirmado*";' + z('D') + ')-SUMIF(' + z('F') + ';"No*";' + z('D') + ')', '#B26A00'],
    ['● No asistirán', '=J5', '=SUMIF(' + z('F') + ';"No*";' + z('D') + ')', '#C62828']].forEach(function (x, i) {
    var r = 12 + i;
    h.getRange('B' + r).setValue(x[0]).setFontWeight('bold').setFontColor(x[3]);
    h.getRange('D' + r).setFormula(x[1]); h.getRange('E' + r).setFormula(x[2]);
    h.getRange('F' + r).setFormula('=TEXT(IFERROR(D' + r + '/$D$15;0);"0%")');
    barra('D' + r, x[3], 'G' + r);
  });
  h.getRange('B15').setValue('Total'); h.getRange('D15').setFormula('=SUM(D12:D14)'); h.getRange('E15').setFormula('=SUM(E12:E14)');
  h.getRange('B15:G15').setFontWeight('bold').setBackground('#F5F6F8');
  h.getRange('D11:F15').setHorizontalAlignment('center');
  titulo('I10:M10', 'MODALIDAD · TAMAÑO DE GRUPO'); cabecera('I11:M11');
  h.getRange('I11').setFormula('=IFERROR(QUERY(\'INVITADOS\'!B2:E' + (FILAS + 1) + ';"select E, count(B), sum(D) where B is not null group by E label E \'Modalidad\', count(B) \'Invitaciones\', sum(D) \'Personas\'";0);"Sin invitados")');
  h.getRange('L11').setFormula('=IFERROR(QUERY(\'INVITADOS\'!B2:D' + (FILAS + 1) + ';"select D, count(B) where B is not null group by D label D \'Personas/inv.\', count(B) \'Invitaciones\'";0);"")');
  titulo('B18:G18', 'ÚLTIMAS CONFIRMACIONES');
  h.getRange('B19').setFormula('=IFERROR(QUERY(\'INVITADOS\'!A2:P' + (FILAS + 1) + ';"select B, K, J where F starts with \'Confirmado\' order by J desc limit 10 label B \'Invitado\', K \'Personas\', J \'Respondió\'";0);"Aún no hay confirmaciones")');
  cabecera('B19:G19');
  titulo('I18:M18', 'REGALOS ELEGIDOS');
  h.getRange('I19').setFormula('=IFERROR(QUERY(\'INVITADOS\'!A2:P' + (FILAS + 1) + ';"select B, I, L where I is not null and I <> \'\' order by L desc limit 10 label B \'Invitado\', I \'Regalo\', L \'Elegido el\'";0);"Aún no hay regalos elegidos")');
  cabecera('I19:M19');
  h.getRange('D20:D30').setNumberFormat('dd/mm/yyyy hh:mm'); h.getRange('K20:K30').setNumberFormat('dd/mm/yyyy hh:mm');
}
