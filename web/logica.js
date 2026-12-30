// Lógica de la invitación — Bodas de Papel, Rubén & Regina.
// Cada invitado abre su enlace personal: /i/<N.º de la hoja>. La hoja de Google responde por el Apps Script
// (google/apps-script.gs): así los celulares de los invitados no quedan a la vista de nadie.
var CONFIG = {
  fecha: '2027-01-10T11:30:00-05:00',
  musica: '/a/perfect-completa.m4a',
  // ▼▼ Pegar aquí la URL que da Google al implementar el Apps Script (termina en /exec) ▼▼
  api: 'https://script.google.com/macros/s/AKfycbyuc8rsQX58QfuW_p6xi7eGaQDaSyWMZ7eDFwRc8Mp3MDn71WOtc3uq_UyMxjb_NjsIfA/exec'
};
// En la computadora se usa el servidor de prueba (herramientas/servidor_local.py), nunca la hoja real.
if (/^(localhost|127\.)/.test(location.hostname)) CONFIG.api = '/api';

function idDelEnlace() {
  try {
    var m = location.pathname.match(/\/i\/([^/?#]+)/);
    return m ? decodeURIComponent(m[1]).trim() : (new URLSearchParams(location.search).get('i') || null);
  } catch (e) { return null; }
}

// «Añadir al calendario»: en iPhone, iPad y Mac se abre el archivo del evento; en los demás, Google Calendar.
var EVENTO = (function () {
  var apple = /iPhone|iPad|iPod|Macintosh/.test(navigator.userAgent);
  if (apple) return { url: '/bodas-de-papel.ics', destino: '_self' };
  var q = { action: 'TEMPLATE', text: 'Bodas de Papel · Rubén & Regina', dates: '20270110T113000/20270110T220000', ctz: 'America/Lima',
    location: 'Iglesia San Antonio Abad, Calle San Antonio 346, Miraflores, Arequipa',
    details: '11:30 a. m. Ceremonia religiosa: Iglesia San Antonio Abad, Calle San Antonio 346, Miraflores, Arequipa.\n2:00 p. m. Recepción: Local de Eventos Inka Palace, Calle Puno 200.' };
  return { url: 'https://calendar.google.com/calendar/render?' + Object.keys(q).map(function (k) { return k + '=' + encodeURIComponent(q[k]); }).join('&'), destino: '_blank' };
})();

function mandar(datos) {
  // text/plain evita la consulta previa (CORS) que Apps Script no responde.
  return fetch(CONFIG.api, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(datos) })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (j) { if (!j.ok && j.error !== 'ya respondido') throw new Error(j.error || 'sin guardar'); return j; });
}

// Bajada automática: después del lazo la invitación baja sola y despacio.
// Con un dedo (o el mouse) apretando la pantalla se queda quieta; al soltar, sigue. Al llegar al final termina.
var BAJADA = { velocidad: 45, espera: 2500, alSoltar: 500, enFormulario: 8000 }; // px por segundo y milisegundos
function bajarSola() {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var raiz = document.documentElement, dedos = 0, mouse = false, pos = null, antes = 0, vivo = true;
  var desde = performance.now() + BAJADA.espera, yVista = window.scrollY;
  function pausa(ms) { pos = null; desde = Math.max(desde, performance.now() + ms); }
  function enForm(t) { return !!(t && t.closest && t.closest('form')); }
  function soltar(t) { pausa(enForm(t) ? BAJADA.enFormulario : BAJADA.alSoltar); }
  function toque(e) {
    dedos = e.touches.length; pos = null;
    // Si la página redibuja lo que se está tocando, el aviso de soltar solo le llega a ese elemento.
    if (e.type === 'touchstart') ['touchend', 'touchcancel'].forEach(function (n) { e.target.addEventListener(n, toque, { passive: true, once: true }); });
    else if (!dedos) soltar(e.target);
  }
  var oye = [
    [document, 'touchstart', toque], [document, 'touchend', toque], [document, 'touchcancel', toque],
    [document, 'mousedown', function () { mouse = true; pos = null; }],
    [window, 'mouseup', function (e) { if (mouse) { mouse = false; soltar(e.target); } }],
    [window, 'blur', function () { mouse = false; }],
    [window, 'wheel', function () { pausa(1500); }],
    [document, 'keydown', function () { pausa(2500); }]
  ];
  oye.forEach(function (o) { o[0].addEventListener(o[1], o[2], { passive: true, capture: true }); });
  // Mantener el dedo no debe abrir el menú de la foto: el celular lo tomaría como si se hubiera soltado.
  document.addEventListener('contextmenu', function (e) { if (dedos && !(e.target.closest && e.target.closest('.ventana,input,textarea'))) e.preventDefault(); });
  function paso(t) {
    if (!vivo) return;
    requestAnimationFrame(paso);
    var dt = Math.min(50, t - antes), y = window.scrollY, foco = document.activeElement; antes = t;
    var quieta = dedos || mouse || raiz.style.overflow === 'hidden' || (foco && /^(INPUT|TEXTAREA|SELECT)$/.test(foco.tagName));
    if (quieta) { pos = null; yVista = y; return; }
    if (pos === null) {
      // Tras un deslizamiento se espera a que la pantalla termine de frenar.
      if (Math.abs(y - yVista) > 0.5) { yVista = y; desde = Math.max(desde, performance.now() + 250); return; }
      if (performance.now() < desde) return;
      pos = y;
    } else if (Math.abs(y - pos) > 3) { yVista = y; pausa(250); return; }
    var fin = raiz.scrollHeight - window.innerHeight;
    if (y >= fin - 2) { vivo = false; oye.forEach(function (o) { o[0].removeEventListener(o[1], o[2], { capture: true }); }); return; }
    pos = Math.min(fin, pos + BAJADA.velocidad * dt / 1000);
    window.scrollTo({ top: pos, left: 0, behavior: 'instant' }); yVista = window.scrollY;
  }
  requestAnimationFrame(paso);
}

class Component extends DCLogic {
  constructor(p) {
    super(p);
    this.state = { puerta: 'cerrada', regalo: '', regaloGuardado: '', ventana: '', avisoRegalo: '', copiado: '', asiste: 'si', cuantos: null, invitado: null, cargado: false, hojaError: false, enviado: false, error: false, sonando: false, qId: idDelEnlace() };
  }
  componentDidMount() {
    this.t = setInterval(() => this.forceUpdate(), 1000);
    // Las fotos de los marcos avanzan solas cada 4 s (cada marco a destiempo); se pausan 7 s si alguien las toca.
    this.carEls = this.carEls || {}; this.carTocado = this.carTocado || {}; this.tick = 0;
    this.tAuto = setInterval(() => {
      this.tick++;
      Object.keys(this.carEls).forEach((n, k) => {
        const el = this.carEls[n];
        if (!el || !el.isConnected || !el.clientWidth || (this.tick + k) % 4 !== 0) return;
        if (Date.now() - (this.carTocado[n] || 0) < 7000) return;
        const total = el.children.length;
        const i = (Math.round(el.scrollLeft / el.clientWidth) + 1) % total;
        el.scrollTo({ left: i * el.clientWidth, behavior: 'smooth' });
      });
    }, 1000);
    this.cargar();
    // El resto de la invitación se arma detrás de la portada, antes de tocar el lazo: así no se congela con la música sonando.
    setTimeout(() => this.setState({ montado: true }), 700);
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    window.addEventListener('popstate', () => this.cerrarRegalo());
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && this.state.ventana === 'abierta') history.back(); });
    // Música: suena con el primer toque en cualquier parte (los navegadores no dejan antes) y solo una vez.
    const a = new Audio();
    a.loop = false; a.preload = 'auto'; a.volume = 0.8; a.src = CONFIG.musica;
    // La canción se baja entera mientras se ve la portada y suena desde la memoria: así no se entrecorta con mala señal.
    // Si tocan el lazo antes de que termine de bajar, suena directo de internet.
    fetch(CONFIG.musica).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then((b) => {
      if (!a.paused || a.currentTime > 0 || this.yaInicio) return;
      a.src = URL.createObjectURL(new Blob([b], { type: 'audio/mp4' }));
    }).catch(() => {});
    a.addEventListener('play', () => this.setState({ sonando: true }));
    a.addEventListener('pause', () => this.setState({ sonando: false }));
    a.addEventListener('ended', () => { this.termino = true; this.setState({ sonando: false, termino: true }); });
    this.audioEl = a;
    this.gesto = () => this.sonar();
    this.eventos = ['pointerdown', 'pointerup', 'touchstart', 'touchend', 'mousedown', 'mouseup', 'click', 'keydown'];
    this.eventos.forEach((ev) => document.addEventListener(ev, this.gesto, { capture: true, passive: true }));
    setTimeout(() => this.sonar(), 300);
  }
  sonar() {
    const a = this.audioEl;
    // La canción arranca una sola vez: después de empezar, ningún toque la vuelve a iniciar.
    if (!a || this.yaInicio || this.termino || this.pausadaPorUsuario || !a.paused) return;
    try {
      const pr = a.play();
      const ok = () => { this.yaInicio = true; this.setState({ sonando: true }); this.eventos.forEach((ev) => document.removeEventListener(ev, this.gesto, { capture: true })); };
      if (pr && pr.then) pr.then(ok).catch(() => {}); else ok();
    } catch (e) {}
  }
  cargar() {
    const id = this.state.qId;
    if (!id || !CONFIG.api) { this.setState({ cargado: true }); return; }
    fetch(CONFIG.api + '?id=' + encodeURIComponent(id) + '&_=' + Date.now())
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((j) => {
        if (!j.ok) { this.setState({ cargado: true, invitado: null }); return; }
        const total = Math.max(1, Number(j.total) || 1);
        const cambio = { cargado: true, hojaError: false, invitado: { id: String(j.id), nombre: String(j.nombre), total }, cuantos: total, regalo: j.regalo || '' };
        cambio.regaloGuardado = cambio.regalo;
        Object.assign(cambio, this.leerRespuesta(j.confirmacion, total)); // si ya respondió, se muestra su respuesta y no se puede cambiar
        this.setState(cambio);
        this.marcarApertura();
      })
      .catch(() => this.setState({ cargado: true, hojaError: true }));
  }
  leerRespuesta(texto, total) {
    const conf = String(texto || '').trim();
    if (/^confirmad/i.test(conf)) return { enviado: true, asiste: 'si', cuantos: parseInt((conf.match(/\d+/) || [])[0], 10) || total };
    return /^no\b/i.test(conf) ? { enviado: true, asiste: 'no' } : {};
  }
  // La hoja anota la apertura cuando el invitado ya desató el lazo (y su nombre ya cargó).
  marcarApertura() {
    const inv = this.state.invitado;
    if (!inv || this.state.puerta === 'cerrada' || this.yaMarco) return;
    this.yaMarco = true;
    mandar({ tipo: 'apertura', id: inv.id }).catch(() => {});
  }
  // El regalo se envía una sola vez; la hoja también lo controla.
  enviarRegalo() {
    const inv = this.state.invitado, elegido = this.state.regalo;
    if (!inv || !elegido || this.state.regaloGuardado || this.state.enviandoRegalo) return;
    this.setState({ enviandoRegalo: true, avisoRegalo: '' });
    mandar({ tipo: 'regalo', id: inv.id, regalo: elegido })
      .then((j) => { const r = j.regalo || elegido; this.setState({ enviandoRegalo: false, regalo: r, regaloGuardado: r }); })
      .catch(() => this.setState({ enviandoRegalo: false, avisoRegalo: 'No se pudo guardar. Inténtalo otra vez.' }));
  }
  abrirRegalo(boton) {
    if (this.state.ventana) return;
    this.botonRegalo = boton;
    this.setState({ ventana: 'abriendo' });
    setTimeout(() => {
      this.setState({ ventana: 'abierta' });
      document.documentElement.style.overflow = 'hidden';
      history.pushState({ regalo: 1 }, ''); // el botón «atrás» del celular cierra la ventana, no la invitación
    }, 650);
  }
  cerrarRegalo() {
    if (this.state.ventana !== 'abierta') return;
    this.setState({ ventana: '' });
    document.documentElement.style.overflow = '';
    if (this.botonRegalo) this.botonRegalo.focus({ preventScroll: true });
  }
  copiar(cual, texto) {
    const listo = (ok) => { this.setState({ copiado: ok ? cual : 'error-' + cual }); clearTimeout(this.tCopia); this.tCopia = setTimeout(() => this.setState({ copiado: '' }), 2500); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(texto).then(() => listo(true), () => listo(false));
    else listo(false);
  }
  // Dibuja el pase del invitado como imagen y lo descarga.
  async guardarPase(nombre, lugares) {
    try { await Promise.all([document.fonts.load("90px 'Great Vibes'"), document.fonts.load('600 30px Cinzel'), document.fonts.load("600 44px 'Cormorant Garamond'")]); } catch (e) {}
    const foto = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = '/a/portada.jpg'; });
    const c = document.createElement('canvas'); c.width = 1080; c.height = 1720;
    const x = c.getContext('2d');
    x.fillStyle = '#56663D'; x.fillRect(0, 0, 1080, 1720);
    x.strokeStyle = '#EBC9C7'; x.lineWidth = 4; x.setLineDash([16, 10]); x.strokeRect(38, 38, 1004, 1644); x.setLineDash([]);
    if (foto) {
      x.save(); x.beginPath(); x.moveTo(290, 730); x.lineTo(290, 350); x.arc(540, 350, 250, Math.PI, 0); x.lineTo(790, 730); x.closePath();
      x.lineWidth = 14; x.strokeStyle = '#F7E4E0'; x.stroke(); x.clip();
      x.drawImage(foto, 290, 60, 500, 500 * foto.height / foto.width); x.restore();
    }
    x.textAlign = 'center';
    const linea = (t, y, fuente, color) => { x.font = fuente; x.fillStyle = color; x.fillText(t, 540, y, 920); };
    linea('NUESTRO ANIVERSARIO', 830, '600 30px Cinzel, serif', '#F1D3D0');
    linea('Rubén & Regina', 930, "100px 'Great Vibes', cursive", '#F7F1E3');
    linea('Bodas de Papel', 1000, "56px 'Great Vibes', cursive", '#F1D3D0');
    linea('PASE DE INVITADO', 1110, '600 28px Cinzel, serif', '#F1D3D0');
    // El nombre se achica hasta entrar en una línea.
    let t = 92; do { x.font = t + "px 'Great Vibes', cursive"; t -= 4; } while (x.measureText(nombre).width > 900 && t > 40);
    linea(nombre, 1215, x.font, '#FFFFFF');
    linea(lugares, 1285, "600 46px 'Cormorant Garamond', serif", '#F7F1E3');
    x.strokeStyle = 'rgba(235,201,199,.6)'; x.lineWidth = 3; x.setLineDash([12, 8]); x.beginPath(); x.moveTo(240, 1330); x.lineTo(840, 1330); x.stroke();
    ['Domingo 10 de enero de 2027', '11:30 a. m. · Iglesia San Antonio Abad', 'Calle San Antonio 346, Miraflores, Arequipa', '2:00 p. m. · Inka Palace, Calle Puno 200'].forEach((l, i) =>
      linea(l, 1400 + i * 62, "600 42px 'Cormorant Garamond', serif", '#F7F1E3'));
    const a = document.createElement('a');
    a.download = 'Pase-Bodas-de-Papel.png'; a.href = c.toDataURL('image/png');
    document.body.appendChild(a); a.click(); a.remove();
  }
  renderVals() {
    const s = this.state;
    const inv = s.invitado;
    const familia = inv ? inv.nombre : '';
    const nombreCorto = familia.split(/\s+/)[0] || '';
    const cupos = inv ? inv.total : 1;
    const varios = cupos > 1;
    const cuantos = Math.min(cupos, Math.max(1, s.cuantos || cupos));
    const casillaBase = 'display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; width: 26px; height: 26px; border-radius: 13px; font-size: 16px; font-weight: 700; ';
    const invitados = [];
    for (let n = 1; n <= cupos; n++) {
      const on = n === cuantos;
      invitados.push({ nombre: n === 1 ? '1 persona' : n + ' personas', marcado: on ? 'true' : 'false', check: on ? '✓' : '',
        estilo: 'display: flex; align-items: center; gap: 12px; width: 100%; min-height: 52px; padding: 8px 14px; border-radius: 10px; text-align: left; cursor: pointer; font-size: 19px; ' + (on ? 'border: 1px solid #56663D; background: #EEF4E2; color: #2F3A22;' : 'border: 1px solid #C9D9AE; background: #FFFFFF; color: #7A8468;'),
        casilla: casillaBase + (on ? 'background: #56663D; color: #F7F1E3; border: 1px solid #56663D;' : 'background: #FFFFFF; color: transparent; border: 1px solid #A9C084;'),
        toggle: () => this.setState({ cuantos: n, error: false }) });
    }
    const conPortada = s.puerta !== 'abierta';
    const f = new Date(CONFIG.fecha);
    const diff = Math.max(0, f.getTime() - Date.now());
    const pad = (n) => String(n).padStart(2, '0');
    const sep = 'display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 0 clamp(7px, 3vw, 12px); min-width: 0; ';
    const cuenta = [
      [Math.floor(diff / 86400000), 'DÍAS'], [Math.floor(diff / 3600000) % 24, 'HORAS'],
      [Math.floor(diff / 60000) % 60, 'MINUTOS'], [Math.floor(diff / 1000) % 60, 'SEGUNDOS']
    ].map((x, i) => ({ valor: pad(x[0]), etiqueta: x[1], estilo: sep + (i < 3 ? 'border-right: 1px solid #B9CD97;' : '') }));
    const chispas = [];
    for (let i = 0; i < 16; i++) {
      const size = 6 + (i * 7) % 9;
      chispas.push({ style: 'left: ' + ((i * 29 + 11) % 100) + '%; width: ' + size + 'px; height: ' + size + 'px; animation-duration: ' + (7 + (i * 13) % 7) + 's; animation-delay: ' + (-((i * 11) % 9)) + 's; opacity: 0.8' });
    }
    const opt = (on) => 'min-height: 50px; border-radius: 10px; font-size: 18px; font-weight: 600; cursor: pointer; ' + (on ? 'border: 1px solid #56663D; background: #56663D; color: #F7F1E3;' : 'border: 1px solid #A9C084; background: #FFFFFF; color: #3F5226;');
    const esSi = s.asiste === 'si';
    const regalos = [['BCP', 'Depósito BCP'], ['Yape', 'Yape'], ['Sobre', 'Lluvia de sobres']].map(([nombre, valor]) => {
      const on = s.regalo === valor;
      return { nombre: on ? nombre + ' ✓' : nombre, marcado: on ? 'true' : 'false', estilo: opt(on), pick: () => { if (!s.enviandoRegalo) this.setState({ regalo: valor, avisoRegalo: '' }); } };
    });
    const textoCopia = (cual, normal) => s.copiado === cual ? 'COPIADO ✓' : s.copiado === 'error-' + cual ? 'MANTÉN PRESIONADO EL NÚMERO' : normal;
    const lugar = (n) => n + (n === 1 ? ' lugar' : ' lugares');
    const tocar = () => { this.pausadaPorUsuario = false; this.sonar(); };
    return {
      car: Object.fromEntries(Object.entries({ retrato: 2, fiestas: 2, paseos: 2, familia: 2, hoy: 1 }).map(([n, total]) => {
        const idx = (s.carrusel && s.carrusel[n]) || 0;
        const pon = (i) => this.setState({ carrusel: Object.assign({}, this.state.carrusel || {}, { [n]: i }) });
        return [n, {
          puntos: Array.from({ length: total > 1 ? total : 0 }, (_, i) => ({ estilo: 'display: block; width: ' + (i === idx ? '16px' : '7px') + '; height: 7px; border-radius: 4px; background: ' + (i === idx ? '#FFFFFF' : 'rgba(255,255,255,0.6)') + '; box-shadow: 0 1px 3px rgba(0,0,0,0.45); transition: width .25s' })),
          ref: (this.refsCar = this.refsCar || {})[n] || (this.refsCar[n] = (el) => { this.carEls[n] = el; }),
          tocado: () => { this.carTocado[n] = Date.now(); },
          onScroll: (e) => { const el = e.currentTarget; const i = Math.round(el.scrollLeft / Math.max(1, el.clientWidth)); if (i !== idx) pon(i); },
          siguiente: (e) => { this.carTocado[n] = Date.now(); const el = e.currentTarget; const i = (Math.round(el.scrollLeft / Math.max(1, el.clientWidth)) + 1) % total; el.scrollTo({ left: i * el.clientWidth, behavior: 'smooth' }); }
        }];
      })),
      pedirFamilia: false, familiaLista: !!inv, mostrarBanner: true,
      bannerTexto: inv ? 'Para ' + familia : 'Nuestras Bodas de Papel',
      tituloTarjeta: inv ? 'INVITACIÓN ESPECIAL PARA' : 'INVITACIÓN PERSONAL',
      familia, nombreCorto, cupos, cuposTexto: lugar(cupos), invitados, hayLista: varios,
      avisoLista: !CONFIG.api ? 'Muy pronto podrás confirmar tu asistencia desde aquí.'
        : !s.qId ? 'Para confirmar, abre el enlace personal que te enviamos por WhatsApp.'
        : !s.cargado ? 'Cargando tu invitación…'
        : s.hojaError ? 'No pudimos cargar tu invitación. Vuelve a abrir el enlace en un momento.'
        : 'No encontramos tu invitación. Revisa el enlace que te enviamos por WhatsApp.',
      preguntaAsiste: varios ? '¿NOS ACOMPAÑARÁN?' : '¿NOS ACOMPAÑARÁS?',
      textoSi: varios ? 'Sí, asistiremos' : 'Sí, asistiré', textoNo: varios ? 'No podremos ir' : 'No podré ir',
      errorTexto: 'No pudimos enviar tu respuesta. Inténtalo de nuevo.', fechaLarga: 'Domingo 10 de enero de 2027', limiteTexto: '5 de enero', cuenta, chispas, regalos, avisoRegalo: s.avisoRegalo,
      calendarioUrl: EVENTO.url, calendarioDestino: EVENTO.destino,
      claseSobres: s.ventana ? 'abre' : '', regaloAbierto: s.ventana === 'abierta', regaloGuardado: s.regaloGuardado,
      puedeElegir: !!inv && !s.regaloGuardado, hayRegalo: !!s.regalo, textoRegalo: s.enviandoRegalo ? 'ENVIANDO…' : 'ENVIAR MI ELECCIÓN',
      abrirRegalo: (e) => this.abrirRegalo(e.currentTarget), enviarRegalo: () => this.enviarRegalo(),
      cerrarRegalo: () => history.back(), cerrarFondo: (e) => { if (e.target === e.currentTarget) history.back(); },
      enfocar: this.refHoja || (this.refHoja = (el) => { if (el) setTimeout(() => el.focus({ preventScroll: true }), 30); }),
      escribirDeseo: !!inv && !s.deseoEnviado, deseoEnviado: !!s.deseoEnviado, errorDeseo: s.errorDeseo || '',
      textoDeseo: s.enviandoDeseo ? 'ENVIANDO…' : 'ENVIAR DESEOS', otroDeseo: () => this.setState({ deseoEnviado: false }),
      enviarDeseo: (e) => {
        e.preventDefault();
        const f = e.currentTarget, nombre = f.elements.nombre.value.trim(), deseo = f.elements.deseo.value.trim();
        if (!inv || s.enviandoDeseo) return;
        if (!nombre || !deseo) { this.setState({ errorDeseo: 'Escribe tu nombre y tus deseos.' }); return; }
        this.setState({ enviandoDeseo: true, errorDeseo: '' });
        mandar({ tipo: 'deseo', id: inv.id, nombre, deseo })
          .then(() => this.setState({ enviandoDeseo: false, deseoEnviado: true }))
          .catch((x) => this.setState({ enviandoDeseo: false, errorDeseo: x.message === 'limite' ? 'Ya recibimos todos tus mensajes. ¡Gracias!' : 'No se pudo enviar. Inténtalo otra vez.' }));
      },
      cuentaBcp: '21599082375002', copiarBcp: () => this.copiar('bcp', '21599082375002'), copiarYape: () => this.copiar('yape', '959414810'),
      textoBcp: textoCopia('bcp', 'COPIAR CUENTA'), textoYape: textoCopia('yape', 'COPIAR NÚMERO'),
      tienePase: s.enviado && esSi && !!inv, paseLugares: cuantos === 1 ? 'Válido para 1 persona' : 'Válido para ' + cuantos + ' personas',
      guardarPase: () => this.guardarPase(familia, cuantos === 1 ? 'Válido para 1 persona' : 'Válido para ' + cuantos + ' personas'),
      contenidoListo: s.montado || !conPortada, mostrarPortada: conPortada, portadaAbierta: !conPortada,
      claseTexto: s.puerta === 'cerrada' ? 'oculto' : 'anima',
      baseAnim: '3.7s',
      claseCarta: s.puerta === 'cerrada' ? 'carta-espera' : 'carta-entra',
      clasePortada: s.puerta === 'abriendo' ? 'abriendo' : '',
      rootExtra: conPortada ? 'height: min(100vh, 880px); overflow: hidden;' : '',
      claseSobre: s.sobre ? 'sb-abre' : 'sb-espera',
      ver: this.refVer || (this.refVer = (el) => {
        if (!el) return;
        if (typeof IntersectionObserver === 'undefined') { el.classList.add('visto'); return; }
        if (!this.io2) this.io2 = new IntersectionObserver((es) => es.forEach((x) => { if (x.isIntersecting) { x.target.classList.add('visto'); this.io2.unobserve(x.target); } }), { threshold: 0.35 });
        this.io2.observe(el);
      }),
      setSobre: this.refSobre || (this.refSobre = (el) => {
        if (!el || this.io) return;
        if (typeof IntersectionObserver === 'undefined') { this.setState({ sobre: true }); return; }
        this.io = new IntersectionObserver((es) => { if (es.some((x) => x.isIntersecting)) { this.io.disconnect(); this.setState({ sobre: true }); } }, { threshold: 0.6 });
        this.io.observe(el);
      }),
      abrir: () => {
        if (s.puerta !== 'cerrada') return;
        this.setState({ puerta: 'abriendo' });
        this.marcarApertura();
        tocar();
        this.tp = setTimeout(() => { this.setState({ puerta: 'abierta' }); try { window.scrollTo(0, 0); } catch (e) {} this.bajada = bajarSola(); }, 5300);
      },
      noLlega: diff > 0, yaLlego: diff === 0,
      esSi: esSi, esNo: !esSi, siStyle: opt(esSi), noStyle: opt(!esSi),
      elegirSi: () => this.setState({ asiste: 'si' }),
      elegirNo: () => this.setState({ asiste: 'no' }),
      error: s.error, enviando: !!s.enviando, textoEnviar: s.enviando ? 'ENVIANDO…' : 'ENVIAR RESPUESTA',
      enviar: (e) => {
        e.preventDefault();
        if (!inv || s.enviando) return;
        this.setState({ enviando: true, error: false });
        mandar({ tipo: 'respuesta', id: inv.id, asiste: esSi, personas: esSi ? cuantos : 0 })
          .then((j) => this.setState(Object.assign({ enviando: false, enviado: true, error: false }, j.error ? this.leerRespuesta(j.confirmacion, cupos) : {})))
          .catch(() => this.setState({ enviando: false, error: true }));
      },
      enviado: s.enviado, noEnviado: !s.enviado,
      gracias: esSi
        ? (cuantos > 1 ? 'Reservamos ' + cuantos + ' lugares para ustedes. ¡Los esperamos!' : 'Tu lugar está reservado. ¡Te esperamos!')
        : 'Te vamos a extrañar. ¡Gracias por avisarnos!',
      tieneMusica: !s.termino,
      musicaLabel: s.sonando ? 'Pausar música' : 'Reproducir música',
      alternarMusica: () => { const a = this.audioEl; if (!a) return; if (!a.paused) { a.pause(); this.pausadaPorUsuario = true; } else if (!this.termino) { this.pausadaPorUsuario = false; a.play().catch(() => {}); } }
    };
  }
}

// Apariciones: cada bloque con .revela / .rev-* aparece al entrar en pantalla (funciona en todos los celulares).
(function () {
  var SEL = '.revela,.rev-izq,.rev-der,.rev-zoom,.rev-fade';
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (x) {
      if (!x.isIntersecting) return;
      var el = x.target;
      // las tarjetas de una lista aparecen una tras otra
      var hermanos = el.parentNode ? Array.prototype.filter.call(el.parentNode.children, function (h) { return h.matches(SEL); }) : [];
      var i = hermanos.indexOf(el);
      el.style.transitionDelay = (i > 0 ? Math.min(i % 4, 3) * 0.08 : 0) + 's';
      el.classList.add('vis');
      io.unobserve(el);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' }) : null;
  function busca() {
    document.querySelectorAll(SEL).forEach(function (el) {
      if (el.__rev) return;
      el.__rev = true;
      if (io) io.observe(el); else el.classList.add('vis');
    });
  }
  var pendiente = false;
  new MutationObserver(function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(function () { pendiente = false; busca(); });
  }).observe(document.getElementById('app'), { childList: true, subtree: true });
  window.addEventListener('load', busca);
})();

// La portada está dibujada a 420 × 800: se achica para que entre completa en el ancho y el alto del celular.
(function () {
  var ancho = 0;
  function ajusta() {
    if (window.innerWidth === ancho) return; // al esconderse la barra del navegador solo cambia el alto: no mover nada
    ancho = window.innerWidth;
    var w = Math.min(ancho, 480), h = window.innerHeight - 56;
    var k = Math.min(1, w / 420, Math.max(h / 800, (w / 420) * 0.8));
    document.documentElement.style.setProperty('--k', k.toFixed(4));
  }
  ajusta();
  window.addEventListener('resize', ajusta);
  window.addEventListener('orientationchange', function () { ancho = 0; setTimeout(ajusta, 300); });
})();

// Lo que no está en pantalla deja de moverse: el celular trabaja menos y la música suena continua.
(function () {
  if (!('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { x.target.classList.toggle('lejos', !x.isIntersecting); }); }, { rootMargin: '120px 0px' });
  new MutationObserver(function () {
    document.querySelectorAll('#app section, #app footer').forEach(function (el) { if (!el.__quieto) { el.__quieto = true; io.observe(el); } });
  }).observe(document.getElementById('app'), { childList: true, subtree: true });
})();

window.invitacion = montarDC(Component, {}, document.getElementById('dc'), document.getElementById('app'));
