'use strict';
/* Osta · Archivo de la colección — web estática que lee data.json (generado por pipeline/update.py). */
const $ = id => document.getElementById(id);
const E = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const N = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const num = n => Number(n || 0).toLocaleString('es-ES');
const cmp = (a, b) => String(a ?? '').localeCompare(String(b ?? ''), 'es', {numeric: true});

const VIEWS = {overview: 'Vista general', collection: 'Mi colección', buildable: 'Puedes montar', missing: 'Me falta', series: 'Series y medallas', diary: 'Diario de excavación', stats: 'Oficio y estadísticas', accounts: 'Libro de cuentas',
  catalogue: 'Catálogo del juego', workshop: 'Pendientes', photos: 'Fotos y dudas', updates: 'Datos y actualizaciones'};
const STATES = {complete: 'Ya completo', buildable: 'Puedes montarlo', repair: 'Pendiente de reparar', incomplete: 'Incompleto', missing: 'Por conseguir'};
const STATE_TAG = {complete: '', buildable: 'blue', repair: 'red', incomplete: 'amber', missing: 'gray'};
const SLOTS = {Liner: 'Interior', Stock: 'Culata', Magazine: 'Cargador', Bolt: 'Cerrojo', Handguard: 'Guardamanos', Grips: 'Cachas',
  PistolGrip: 'Empuñadura', Visor: 'Visor', Shell: 'Calota', Scope: 'Óptica', GasTube: 'Tubo de gases', Barrel: 'Cañón',
  Part1: 'Pieza 1', Part2: 'Pieza 2', Part3: 'Pieza 3'};
const HOUSES = [
  ['Estonia', 'Rusia imperial, URSS, Báltico y bloque oriental; caza y transformaciones civiles aparte.'],
  ['Francia', 'Alemania, Reino Unido, Estados Unidos, Francia y Bélgica, por tipo y año del modelo.'],
  ['Afganistán', 'Guerra Fría oriental, material occidental moderno y tradición regional.'],
  ['Balcanes', 'Lo de Yugoslavia, en la casa de Livno.']];
// Revisiones fotográficas ya hechas (capturas de la partida en media/).
const REVIEWED = [
  ['pickelhaube-1891', 'M1891 Pickelhaube', 'Configuración visible de 1897 o posterior por la escarapela imperial. Nombre del juego conservado.', 'EE-1030'],
  ['pickelhaube-1915', 'M1915 Pickelhaube', 'Herrajes grises compatibles con el patrón de 1915. No se atribuye regimiento ni fabricante.', 'EE-1029'],
  ['gas-mask-canister', 'Bote antigás alemán', 'Equipo de campaña y protección antigás. 1938 procede de la denominación del juego.', 'EE-466'],
  ['charge-1kg', 'Carga alemana de 1 kg', 'Ingenieros y demolición. Atribución probable a Sprengbüchse 24; sin marcajes que confirmen el modelo.', 'EE-9'],
  ['mk108-round', 'Cartucho de 30 mm MK 108', 'Munición de aviación alemana. Familia identificada; carga exacta del proyectil sin confirmar.', 'EE-22'],
  ['german-88mm', '88 mm · conjunto montado', 'Vaina y German 88mm Shell. No se asigna a un cañón concreto ni se trata como vaina vacía.', 'EE-178'],
  ['german-77mm-gas', '7,7 cm · variante química del juego', 'Lleva 7,7cm Mustard Gas Shell. El archivo 77mmBlueCross no confirma su categoría química histórica.', 'EE-385'],
  ['german-77mm-shrapnel', '7,7 cm · metralla patrón 1896', 'Lleva 7,7cm 1896 Shrapnel Shell. Objetivo distinto y completo, separado de la variante química.', 'EE-384'],
  ['sd70', 'SD 70 · bomba aérea', 'Luftwaffe, Segunda Guerra Mundial. Cola de aletas visible; subtipo y espoleta sin atribuir.', 'EE-23'],
  ['french-37x149r', '37×149R · familia SA38', 'Francia. Referencia 1938 del sistema de carro; proyectil y fabricación concretos sin confirmar.', 'EE-395'],
  ['french-37x94r', '37×94R · familia antigua', 'Francia como origen de familia. Referencia francesa 1885; patrón exacto del proyectil sin confirmar.', 'EE-397'],
  ['french-75mm-shrapnel', '75 mm · probable familia 1897', 'Francia. Rasgos compatibles con metralla Mle 1897; fecha del patrón probable, no de fabricación.', 'EE-54'],
  ['french-25x194r', '25×194R · Hotchkiss anticarro', 'Francia. Referencia 1934 del sistema anticarro; año del cartucho y fabricante sin confirmar.', 'EE-1080'],
  ['us-m49a2-60mm', 'M49A2 · mortero de 60 mm', 'Estados Unidos · Segunda Guerra Mundial. Documentado en octubre de 1944; adopción y fabricación del ejemplar sin confirmar.', 'EE-34'],
  ['us-m43-81mm', 'M43 · mortero de 81 mm', 'Estados Unidos · Segunda Guerra Mundial. Documentado en abril de 1943; subvariante exacta y fabricación sin confirmar.', 'EE-45'],
  ['bar-m1918a2', 'BAR · M1918A2 probable', 'Estados Unidos. Apoyo abatible en la cantonera, bípode junto a la bocacha y asa: patrón de 1938, no el M1918 original.', 'EE-1071'],
  ['soviet-120mm', '120 mm · familia OF-843 probable', 'URSS · mortero 120-PM-38. Cuerpo en lágrima con ranuras y cola larga de aletas; variante y fabricación sin confirmar.', 'EE-483'],
  ['brown-bess', 'Brown Bess · Short Land probable', 'Reino Unido. Baqueta de acero y cuatro abrazaderas aparentes: Land Pattern, no India Pattern. Ca. 1768; Long Land tardío sin descartar.', 'EE-138'],
  ['frolovka', 'Frolovka · parecida a la R-32', 'URSS · escopeta de caza monotiro sobre Mosin. Mira anular del 1891/30: posterior a 1930, posguerra probable. Calibre y fábrica sin confirmar.', 'EE-669']];
const REPO_URL = 'https://github.com/manuelrodriguezacosta05-tech/osta-archivo-coleccion';
const PAGE_SIZE = 30;

let D = null, view = 'overview', page = 1, rows = [], workshop = 'repair', filters = baseFilters();
let byRef = new Map();

function baseFilters() { return {q: '', house: '', origin: '', nation: '', category: '', section: '', state: '', sort: 'year', original: true, exhibit: false, completed: false}; }
const tag = (s, c = '') => '<span class="tag ' + c + '">' + E(s) + '</span>';
const stamp = (s, c = '') => '<span class="stamp ' + c + '">' + E(s) + '</span>';
const badge = s => s === 'repair' ? stamp(STATES[s]) : tag(STATES[s] || s, STATE_TAG[s]);
const house = h => '<span class="h" data-h="' + E(h) + '"><i class="sw"></i>' + E(h) + '</span>';
const fmtDate = s => { if (!s) return 'pendiente'; const d = new Date(String(s).slice(0, 10) + 'T12:00:00Z'); return isNaN(d) ? s : new Intl.DateTimeFormat('es-ES', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'}).format(d); };
const fmtDateTime = s => { const d = new Date(s); return isNaN(d) ? (s || '') : new Intl.DateTimeFormat('es-ES', {dateStyle: 'long', timeStyle: 'short'}).format(d); };
const slotName = s => SLOTS[s] || s;
const doubts = () => (D.meta.doubts || []);
const ICON = {arrow: '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
  down: '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v12M6 11l6 6 6-6M5 20h14"/></svg>',
  check: '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  ext: '<svg class="i" viewBox="0 0 24 24" aria-hidden="true" style="width:14px;height:14px"><path d="M14 5h5v5M19 5l-8 8M18 14v5H5V6h5"/></svg>'};

function toast(t) { const el = $('toast'); el.textContent = t; el.style.display = 'block'; clearTimeout(toast.t); toast.t = setTimeout(() => el.style.display = 'none', 4500); }
function closeNav() { document.body.classList.remove('nav-open'); $('menu').setAttribute('aria-expanded', 'false'); }

function navigate(v, query) {
  view = VIEWS[v] ? v : 'overview'; filters = baseFilters(); if (query) filters.q = query; page = 1;
  if (location.hash !== '#' + view) history.pushState(null, '', '#' + view); closeNav(); render(); window.scrollTo({top: 0}); $('main').focus({preventScroll: true});
}
function heading(title, subtitle, actions = '') {
  return '<div class="page-heading"><div><h1>' + E(title) + '</h1><p class="subtitle">' + E(subtitle) + '</p></div>' + actions + '</div>';
}
const originals = () => D.variants.filter(v => v.original_option !== false);
function buildableCount() { return originals().filter(v => v.state === 'buildable').length; }
function navCounts() {
  return {good: D.meta.good_count, buildable: buildableCount(), missing: originals().filter(v => v.state !== 'complete').length,
    series: D.series.sets.filter(s => s.medal).length, diary: D.diario.length, catalogue: D.meta.catalogue_count, workshop: D.meta.repair_count + D.meta.incomplete_count, doubts: D.meta.photos_pending + doubts().length};
}

function render() {
  document.querySelectorAll('#nav a').forEach(a => { const on = a.dataset.view === view; a.classList.toggle('active', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  $('breadcrumb').innerHTML = 'Archivo / <b>' + E(VIEWS[view]) + '</b>';
  document.title = VIEWS[view] + ' · Osta · Archivo de la colección';
  $('sidebar-revision').textContent = D.meta.revision;
  // Cada entrada del menú lleva una barra cuyo largo es su número exacto respecto al inventario.
  const c = navCounts(), max = Math.max(D.meta.inventory_count, ...Object.values(c));
  for (const [k, n] of Object.entries(c)) { $('nav-' + k).textContent = num(n); $('ext-' + k).style.setProperty('--w', (100 * n / max).toFixed(2) + '%'); }
  $('alerts').innerHTML = (D.meta.alerts || []).map(a => '<div class="callout alert"><b>' + E(a.tipo) + '.</b> ' + E(a.detalle) + '</div>').join('');
  if (view === 'overview') renderOverview(); else if (view === 'photos') renderPhotos(); else if (view === 'updates') renderUpdates(); else if (view === 'series') renderSeries(); else if (view === 'diary') renderDiary(); else if (view === 'stats') renderStats(); else if (view === 'accounts') renderAccounts(); else renderList();
}

/* ---------- Vista general: el plano de las tres casas ---------- */
function wing([h, text]) {
  const shown = D.inventory.filter(r => r.display_house === h && r.display_selected && r.health_group === 'good');
  const counts = new Map(); for (const r of shown) counts.set(r.section, (counts.get(r.section) || 0) + 1);
  const rooms = [...counts.entries()].sort((a, b) => b[1] - a[1] || cmp(a[0], b[0]));
  const top = rooms.length ? rooms[0][1] : 1;
  const isWide = n => n / shown.length >= 0.25;
  // Con dos columnas, si las salas dejan un hueco al final, la última ocupa la fila entera.
  const slots = rooms.reduce((t, [, n]) => t + (isWide(n) ? 2 : 1), 0);
  const cells = rooms.map(([s, n], i) => {
    const f = 100 * n / top, wide = isWide(n) || (i === rooms.length - 1 && slots % 2 === 1);
    const label = '<b>' + n + '</b><span>' + E(s) + '</span>';
    return '<button class="room' + (wide ? ' span2' : '') + '" data-room="' + E(h) + '" data-section="' + E(s) + '" style="--f:' + f.toFixed(1) + '%" title="' + E(s) + ': ' + n + ' piezas en exposición"><span class="lbl">' + label + '</span><span class="lbl over" aria-hidden="true">' + label + '</span></button>';
  }).join('') || '<p>Sin piezas seleccionadas para esta casa.</p>';
  return '<section class="wing" data-h="' + E(h) + '"><header><h2>' + E(h) + '</h2><b>' + num(shown.length) + '</b></header><p>' + E(text) + '</p><div class="rooms">' + cells + '</div></section>';
}
function figure(value, text, label, go) {
  return '<button class="figure" data-go="' + go + '" title="' + E(label) + '"><strong>' + value + '</strong><span>' + E(text) + '</span></button>';
}
function renderOverview() {
  const m = D.meta, orig = originals(), achieved = orig.filter(v => v.state === 'complete').length;
  const ds = doubts().length, build = orig.filter(v => v.state === 'buildable').sort((a, b) => cmp(a.title, b.title));
  const last = m.autosync && m.autosync.last_scan;
  $('main').innerHTML =
    '<div class="overview-head"><h1>La colección,<br>sala por sala</h1><div class="revision"><span>Revisión ' + E(last ? fmtDateTime(last) : m.revision) + '</span>' +
    (ds ? '<button class="row-title" data-go="photos">' + stamp(ds === 1 ? '1 duda abierta' : ds + ' dudas abiertas') + '</button>' : stamp('Sin dudas', 'green')) + '</div></div>' +
    '<div class="figures">' +
    figure(num(m.inventory_count), (D.inventory.some(r => r.origin === 'En camino por correo') ? 'objetos entre las casas y los que van por correo' : D.inventory.some(r => r.origin === 'En el coche') ? 'objetos entre las casas y el coche' : 'objetos en las cuatro casas'), 'Inventario', 'collection') +
    figure(num(m.display_count), 'en buen estado y seleccionados', 'En exposición', 'collection') +
    figure(num(achieved) + '<small> / ' + num(orig.length) + '</small>', 'opciones originales completas', 'Objetivos cubiertos', 'missing') +
    figure(num(build.length), 'con tus repuestos sueltos', 'Puedes montar', 'buildable') +
    '</div>' +
    '<div class="plan">' + HOUSES.map(wing).join('') + '</div>' +
    '<div class="plan-note"><span class="note">Propuesta de exposición: cada sala se rellena según sus piezas expuestas. No se ha movido nada en la partida.</span><button class="link" data-go="collection">Ver toda la colección</button></div>' +
    '<div class="next"><section class="panel"><h2>Puedes montar ahora</h2><ul class="ledger">' +
    (build.slice(0, 5).map(v => '<li><div><button class="row-title" data-detail="variant" data-key="' + E(v.id) + '"><strong>' + E(v.title) + '</strong></button><small>Base ' + E(v.plan.ref) + ' · ' + E(v.plan.available.map(g => slotName(g.slot)).join(', ')) + '</small></div><span>' + house(v.display_house) + '</span></li>').join('') || '<li><span>Ningún montaje disponible con los repuestos actuales.</span></li>') +
    '</ul>' + (build.length > 5 ? '<p style="margin:12px 0 0"><button class="link" data-go="buildable">Ver los ' + build.length + ' montajes</button></p>' : '') + '</section>' +
    '<section class="panel"><h2>Taller</h2><ul class="ledger">' +
    '<li><div><button class="row-title" data-workshop="repair"><strong>Pendientes de reparar</strong></button><small>Dañados, incluidos los que también necesitan piezas</small></div><b>' + num(m.repair_count) + '</b></li>' +
    '<li><div><button class="row-title" data-workshop="incomplete"><strong>Incompletos</strong></button><small>Sin daño, con montaje pendiente</small></div><b>' + num(m.incomplete_count) + '</b></li>' +
    '<li><div><button class="row-title" data-go="photos"><strong>Fotos y dudas</strong></button><small>Identificaciones por confirmar y casos que el lector no decide solo</small></div><b>' + num(m.photos_pending + ds) + '</b></li>' +
    '</ul></section></div>' +
    '<div class="section-heading"><h2>De tu colección</h2><button class="link" data-go="photos">Todas las piezas revisadas</button></div>' +
    '<div class="gallery">' + REVIEWED.slice(0, 5).map(plate).join('') + '</div>' +
    '<div class="status"><b>Estado de los datos.</b> ' + HOUSES.map(([h]) => h + ': guardado del ' + E(fmtDate(m.snapshot_dates[h]))).join(' · ') + '. ' + E(m.scope) + '</div>';
}
function plate([im, n, t, ref]) {
  const r = byRef.get(ref);
  return '<figure class="plate"><img src="media/' + im + '.webp" alt="Captura de la partida: ' + E(n) + '" loading="lazy" width="1600" height="900"><figcaption><b>' + E(n) + '</b><small>' + E(ref) + (r ? ' · ' + E(r.display_house) : '') + '</small>' +
    (r ? '<button class="row-title link" data-detail="inventory" data-key="' + E(ref) + '">Abrir ficha</button>' : '') + '</figcaption></figure>';
}

/* ---------- Listas ---------- */
const isObjectives = () => view === 'missing' || view === 'buildable';
function dataForView() {
  if (view === 'buildable') return D.variants.filter(v => v.state === 'buildable');
  if (view === 'collection') return D.inventory.filter(r => r.health_group === 'good');
  if (view === 'workshop') return D.inventory.filter(r => r.health_group === workshop);
  if (view === 'catalogue') return D.catalogue;
  return D.variants.filter(v => filters.completed || v.state !== 'complete');
}
const fieldCategory = r => r.category || r.group || r.piece_type;
function selectFilter(data, id, label, key, first = 'Todos') {
  const opts = [...new Set(data.map(key).filter(Boolean))].sort(cmp);
  if (filters[id] && !opts.includes(filters[id])) opts.unshift(filters[id]);
  return '<label>' + label + '<select id="filter-' + id + '"><option value="">' + first + '</option>' + opts.map(s => '<option value="' + E(s) + '"' + (filters[id] === s ? ' selected' : '') + '>' + E(s) + '</option>').join('') + '</select></label>';
}
function renderList() {
  const texts = {
    collection: ['Mi colección', 'Sólo objetos sin daño marcado ni montajes incompletos. Cada ficha conserva sus piezas exactas.'],
    buildable: ['Puedes montar con tus piezas', 'Conjuntos que puedes completar con una base y repuestos sueltos que ya tienes. Abre una ficha para ver nombres exactos y referencias.'],
    missing: ['Qué me falta', 'Objetivos sin completar: modelos, culatas, interiores y otras opciones dentro de conjuntos completos. Una pieza suelta no cuenta como un arma o casco completo.'],
    catalogue: ['Catálogo del juego', num(D.meta.catalogue_count) + ' modelos y objetos confirmados en la instalación analizada. Distingue lo que posees de lo que aún no aparece en tus guardados.'],
    workshop: ['Pendientes', 'Objetos fuera de la lista principal, separados según necesiten reparación o piezas para terminar su montaje.']}[view];
  const data = dataForView();
  let f = '<div class="filters"><label class="search">Buscar objeto, pieza o referencia<input id="filter-q" type="search" value="' + E(filters.q) + '" placeholder="M1 Carbine, SSh-36, Interior M17, EE-778…" autocomplete="off"></label>' +
    selectFilter(data, 'house', 'Casa recomendada', r => r.display_house, 'Todas') +
    (view === 'collection' || view === 'workshop' ? selectFilter(data, 'origin', 'Ubicación guardada', r => r.origin, 'Todas') : '') + selectFilter(data, 'nation', 'País / nación', r => r.nation) +
    selectFilter(data, 'category', 'Categoría', fieldCategory) + selectFilter(data, 'section', 'Sección', r => r.section, 'Todas');
  f += isObjectives() ? selectFilter(data, 'state', 'Estado', r => STATES[r.state])
    : '<label>Ordenar<select id="filter-sort">' + [['year', 'Año del modelo'], ['name', 'Nombre · A–Z'], ['house', 'Casa y sección'], ['nation', 'País / nación']].map(([v, l]) => '<option value="' + v + '"' + (filters.sort === v ? ' selected' : '') + '>' + l + '</option>').join('') + '</select></label>';
  f += '</div>';
  const extras = isObjectives()
    ? '<label class="check"><input id="compatible" type="checkbox"' + (!filters.original ? ' checked' : '') + '> Incluir montajes compatibles no originales</label>' + (view === 'missing' ? '<label class="check"><input id="completed" type="checkbox"' + (filters.completed ? ' checked' : '') + '> Mostrar también completos</label>' : '')
    : view === 'collection' ? '<label class="check"><input id="exhibit" type="checkbox"' + (filters.exhibit ? ' checked' : '') + '> Sólo selección para exposición</label>' : '';
  $('main').innerHTML = heading(texts[0], texts[1], '<button class="btn" id="export">' + ICON.down + 'Exportar esta lista</button>') +
    (view === 'workshop' ? '<div class="chips"><button class="chip ' + (workshop === 'repair' ? 'active' : '') + '" data-workshop="repair">Irrecuperables / pendientes de reparar · ' + num(D.meta.repair_count) + '</button><button class="chip ' + (workshop === 'incomplete' ? 'active' : '') + '" data-workshop="incomplete">Incompletos · ' + num(D.meta.incomplete_count) + '</button></div><p class="note">Si está dañado e incompleto, aparece sólo en pendientes de reparar. La ficha conserva todos sus faltantes.</p>' : '') +
    (view === 'missing' ? '<div class="callout"><b>Una fila por modelo. El CSV incluye una fila por objetivo.</b> Cada pieza (cargador, culata, cerrojo…) muestra sus opciones: <span class="opt complete">' + ICON.check + 'ya la tienes montada</span> <span class="opt buildable">puedes montarla</span> <span class="opt missing">te falta</span>. Pulsa una opción para ver la ficha. Por defecto, sólo piezas originales del juego.</div>'
      : isObjectives() ? '<div class="callout"><b>Objetivos de montaje.</b> Se comprueba cada opción dentro de un conjunto completo. Por defecto se muestran las piezas originales del juego; los montajes compatibles no originales se pueden incluir aparte.</div>' : '') +
    f + '<div class="filter-extras"><span id="result-count" aria-live="polite"></span><div>' + extras + '<button class="btn" id="reset-filters">Limpiar filtros</button></div></div>' +
    '<div class="table-wrap"><table><thead id="table-head"></thead><tbody id="table-body"></tbody></table></div>' +
    '<div class="pager"><span id="page-info"></span><div><button class="btn" id="prev">Anterior</button><button class="btn" id="next">Siguiente</button></div></div>' +
    (isObjectives() ? '<p class="note">«Puedes montarlo» usa repuestos sueltos sin daño y no desmonta otras armas. Los repuestos no se reservan entre objetivos: varios pueden necesitar la misma pieza.</p>' : '');
  for (const id of ['q', 'house', 'origin', 'nation', 'category', 'section', 'state', 'sort']) {
    const el = $('filter-' + id); if (el) el.addEventListener(id === 'q' ? 'input' : 'change', e => { filters[id] = e.target.value; page = 1; applyFilters(); });
  }
  const bind = (id, fn) => { if ($(id)) $(id).onchange = e => { fn(e.target.checked); page = 1; applyFilters(); }; };
  bind('compatible', c => filters.original = !c); bind('exhibit', c => filters.exhibit = c);
  if ($('completed')) $('completed').onchange = e => { filters.completed = e.target.checked; page = 1; renderList(); };
  $('reset-filters').onclick = () => { filters = baseFilters(); page = 1; renderList(); };
  $('prev').onclick = () => { page--; drawRows(); }; $('next').onclick = () => { page++; drawRows(); };
  $('export').onclick = exportRows;
  applyFilters();
}
function searchable(r) {
  return N([r.en, r.name, r.title, r.ref, r.family, r.identification, r.target?.name, r.target?.en, ...(r.mounted || []).flatMap(p => [p.name, p.en]),
    ...(r.refs || []), ...(r.base_refs || []), ...(r.plan ? r.plan.missing.flatMap(g => g.options.flatMap(o => [o.name, o.en])) : [])].join(' '));
}
function applyFilters() {
  const f = filters, q = N(f.q);
  rows = dataForView().filter(r => (!f.house || r.display_house === f.house) && (!f.origin || r.origin === f.origin) && (!f.nation || r.nation === f.nation) &&
    (!f.category || fieldCategory(r) === f.category) && (!f.section || r.section === f.section) && (!f.state || STATES[r.state] === f.state) &&
    (!isObjectives() || !f.original || r.original_option !== false) && (view !== 'collection' || !f.exhibit || r.display_selected) &&
    (!q || searchable(r).includes(q)));
  rows.sort((a, b) => f.sort === 'name' ? cmp(a.name, b.name) : f.sort === 'nation' ? cmp(a.nation, b.nation) || cmp(a.name, b.name)
    : f.sort === 'house' ? cmp(a.display_house, b.display_house) || cmp(a.section, b.section) || cmp(a.name, b.name)
      : (a.year || 9999) - (b.year || 9999) || cmp(a.name, b.name));
  drawRows();
}
function variantHint(r) {
  const parts = r.mounted || [], interesting = parts.filter(p => /stock|liner|visor|handguard/i.test(p.en || p.name) || (/\/UXO\/Casings\//.test(r.class || '') && p.slot === 'Shell'));
  if (interesting.length) return interesting.map(p => p.name).join(' · ');
  if (r.complete === false && /Helmets\//.test(r.class) && !parts.length) return 'Sin interior / piezas montadas';
  return r.piece_type;
}
const mountedSlot = (p, r) => p.slot === 'Shell' && /\/UXO\//.test(r.class || '') ? 'Proyectil' : slotName(p.slot);
const gapText = g => slotName(g.slot) + ': ' + g.options.map(o => o.name + (g.options.filter(x => x.name === o.name).length > 1 ? ' [' + o.asset + ']' : '')).join(' / ');
function healthMark(r) {
  if (r.doubt) return stamp('Duda', 'amber');
  if (r.health_group === 'repair') return stamp('Irrecuperable');
  return tag(r.complete === false ? 'Incompleto' : r.complete === true ? 'Completo' : 'Objeto independiente', r.complete === false ? 'amber' : '');
}
// País y sección dicen lo mismo («Rusia imperial» / «Rusia imperial», «Reino Unido / Commonwealth» / «Reino Unido y Commonwealth»).
const sameAs = (nation, section) => { const a = N(nation).split('/')[0].trim(); return !a || N(section).startsWith(a); };
// «Me falta» agrupa los objetivos por modelo: una fila por arma o casco, con sus ranuras y opciones.
const modelKey = v => v.id.split('|')[0];
const optionLabel = v => v.title.startsWith(v.name + ' · ') ? v.title.slice(v.name.length + 3) : v.axis === 'Montaje completo' ? 'El modelo completo' : v.title;
const OPTION_TAG = {complete: '', buildable: 'blue', incomplete: 'amber', repair: 'red', missing: 'gray'};
let allByModel = null;
function drawGroups() {
  if (!allByModel) { allByModel = new Map(); for (const v of D.variants) { const k = modelKey(v); if (!allByModel.has(k)) allByModel.set(k, []); allByModel.get(k).push(v); } }
  const groups = new Map();
  for (const r of rows) { const k = modelKey(r); if (!groups.has(k)) groups.set(k, new Set()); groups.get(k).add(r.id); }
  const list = [...groups], pages = Math.max(1, Math.ceil(list.length / PAGE_SIZE)); page = Math.min(Math.max(page, 1), pages);
  $('result-count').textContent = num(list.length) + ' modelos · ' + num(rows.length) + (filters.completed ? ' objetivos' : ' objetivos pendientes');
  $('page-info').textContent = 'Página ' + page + ' de ' + pages + ' · ' + (list.length ? ((page - 1) * PAGE_SIZE + 1) + '–' + Math.min(page * PAGE_SIZE, list.length) : '0') + ' de ' + num(list.length) + ' modelos';
  $('prev').disabled = page === 1; $('next').disabled = page === pages;
  $('table-head').innerHTML = '<tr><th>MODELO</th><th>CASA Y SALA</th><th>OPCIONES POR PIEZA</th><th>ESTADO</th></tr>';
  $('table-body').innerHTML = list.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE).map(([k, ids]) => {
    // Las opciones ya completas se enseñan como contexto aunque el filtro las oculte; las del filtro mandan.
    const all = allByModel.get(k).filter(v => ids.has(v.id) || (v.state === 'complete' && (!filters.original || v.original_option !== false)));
    const r = all.find(v => ids.has(v.id)), slots = new Map();
    for (const v of all) { const s = slotName(v.axis); if (!slots.has(s)) slots.set(s, []); slots.get(s).push(v); }
    const done = all.filter(v => v.state === 'complete').length, best = ['buildable', 'incomplete', 'repair', 'missing'].find(s => all.some(v => ids.has(v.id) && v.state === s)) || 'complete';
    const content = '<dl class="slots">' + [...slots].map(([s, vs]) => '<div><dt>' + E(s) + '</dt><dd>' + vs.map(v =>
      '<button class="opt ' + v.state + '" data-detail="variant" data-key="' + E(v.id) + '" title="' + E(STATES[v.state] + (v.original_option === false ? ' · compatible, no original' : '')) + '">' +
      (v.state === 'complete' ? ICON.check : '') + E(optionLabel(v)) + (v.original_option === false ? '<i>no orig.</i>' : '') + '</button>').join('') + '</dd></div>').join('') + '</dl>';
    return '<tr class="model-row"><td><strong class="model-name">' + E(r.name) + '</strong><div class="ref">' + num(done) + ' de ' + num(all.length) + ' conseguidas</div></td>' +
      '<td><div class="house-cell">' + house(r.display_house) + '<small>' + E(r.section) + '</small>' + (sameAs(r.nation, r.section) ? '' : '<small>' + E(r.nation) + '</small>') + '</div></td><td>' + content + '</td><td>' + badge(best) + '</td></tr>';
  }).join('') || '<tr><td colspan="4" class="empty">No hay resultados con estos filtros. Prueba a limpiar la búsqueda.</td></tr>';
}
function drawRows() {
  if (view === 'missing') return drawGroups();
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE)); page = Math.min(Math.max(page, 1), pages);
  const kind = isObjectives() ? 'variant' : view === 'catalogue' ? 'catalogue' : 'inventory';
  $('result-count').textContent = num(rows.length) + (view === 'buildable' ? ' montajes disponibles' : isObjectives() ? (filters.completed ? ' objetivos de colección' : ' objetivos pendientes') : kind === 'catalogue' ? ' modelos del catálogo' : ' objetos');
  $('page-info').textContent = 'Página ' + page + ' de ' + pages + ' · ' + (rows.length ? ((page - 1) * PAGE_SIZE + 1) + '–' + Math.min(page * PAGE_SIZE, rows.length) : '0') + ' de ' + num(rows.length);
  $('prev').disabled = page === 1; $('next').disabled = page === pages;
  $('table-head').innerHTML = '<tr><th>' + (kind === 'variant' ? 'OBJETIVO COMPLETO' : 'OBJETO / MODELO') + '</th><th>CASA Y SALA</th><th>' + (kind === 'variant' ? 'QUÉ FALTA / QUÉ TIENES' : kind === 'catalogue' ? 'PRESENCIA EN EL GUARDADO' : 'MONTAJE / ESTADO') + '</th><th>' + (kind === 'variant' ? 'ESTADO' : 'FECHA DEL MODELO') + '</th></tr>';
  $('table-body').innerHTML = rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE).map(r => {
    const key = kind === 'inventory' ? r.ref : r.id; let content, last;
    if (kind === 'variant') {
      const gaps = r.plan.missing;
      if (view === 'buildable') content = '<div class="subparts">' + r.plan.available.flatMap(g => g.available.map(p => '<div><b>' + E(p.name) + '</b><small>' + E(p.refs.join(', ')) + '</small></div>')).join('') + '</div><small>Base propuesta: ' + E(r.plan.ref) + '</small>';
      else content = '<div class="subparts">' + (gaps.length ? gaps.slice(0, 3).map(g => '<div>' + E(gapText(g)) + '</div>').join('') + (gaps.length > 3 ? '<div>+' + (gaps.length - 3) + ' necesidades · ver ficha</div>' : '') : 'Las piezas necesarias están disponibles.') + '</div>' +
        (r.plan.available.length ? '<small>Repuestos disponibles: ' + r.plan.available.map(g => E(slotName(g.slot))).join(', ') + '</small>' : '') + (r.plan.ref ? '<small>Base propuesta: ' + E(r.plan.ref) + '</small>' : '');
      last = badge(r.state);
    } else if (kind === 'catalogue') {
      content = '<strong>' + num(r.good) + ' en buen estado</strong><small>' + num(r.owned) + ' objetos en total · ' + E(r.category) + '</small>'; last = E(r.date || 'Sin fecha contrastada');
    } else {
      content = '<div class="subparts">' + E(variantHint(r)) + '</div>' + healthMark(r) + (r.original === false ? ' ' + stamp('No original', 'amber') : ''); last = E(r.date || 'Sin fecha contrastada');
    }
    const sub = kind === 'inventory' ? r.ref + ' · guardado en ' + r.origin : kind === 'variant' ? slotName(r.axis) + (r.original_option === false ? ' · compatible, no original' : '') : r.category;
    return '<tr><td><button class="row-title" data-detail="' + kind + '" data-key="' + E(key) + '"><strong>' + E(r.title || r.name) + '</strong></button><div class="ref">' + E(sub) + '</div></td>' +
      '<td><div class="house-cell">' + house(r.display_house) + '<small>' + E(r.section) + '</small>' + (sameAs(r.nation, r.section) ? '' : '<small>' + E(r.nation) + '</small>') + '</div></td><td>' + content + '</td><td>' + last + '</td></tr>';
  }).join('') || '<tr><td colspan="4" class="empty">No hay resultados con estos filtros. Prueba a limpiar la búsqueda.</td></tr>';
}

/* ---------- Fichas ---------- */
const field = (k, v) => v ? '<div class="detail-field"><small>' + E(k) + '</small><p>' + E(v) + '</p></div>' : '';
function historical(r) {
  if (!r.historical_origin) return '';
  return '<h3>Revisión histórica</h3><div class="detail-grid">' + field('Origen histórico', r.historical_origin) + field('Qué fecha estamos usando', r.date_basis) +
    field('Grado de identificación', r.historical_status) + field('Datos contrastados', r.confirmed_details) + field('Lo que sigue sin confirmar', r.uncertain_details) +
    '</div><ul class="part-list">' + (r.historical_sources || []).map(s => '<li><a class="link" target="_blank" rel="noopener" href="' + E(s.url) + '">' + E(s.title) + ' ' + ICON.ext + '</a></li>').join('') + '</ul>';
}
// Qué cambiar para que quede como cada conjunto de los que admite ese modelo. Las sueltas son las que hay en buen estado en cualquier casa.
function setsFor(r) {
  const path = r.class.split(' ').pop(), sets = D.conjuntos && D.conjuntos.modelos[path];
  if (!sets) return '';
  const name = p => D.conjuntos.piezas[p], low = s => s.charAt(0).toLowerCase() + s.slice(1);
  const loose = p => D.inventory.filter(x => x.class.endsWith(' ' + p) && x.health_group === 'good').length;
  const have = new Map(r.mounted.map(p => [p.path, p])), known = {};
  sets.forEach(c => c.p.forEach(([slot, l]) => l.forEach(p => { known[p] = slot; })));
  const items = sets.map(c => {
    const todo = c.p.filter(([, l]) => !l.some(p => have.has(p))).map(([slot, l]) => {
      const best = l.slice().sort((a, b) => loose(b) - loose(a))[0], now = r.mounted.find(p => known[p.path] === slot), n = loose(best);
      return '<li>' + E(now ? 'Cambia ' + low(name(now.path) || now.name) + ' por ' + low(name(best)) : 'Pon ' + low(name(best))) + '<small>' + (n ? 'Tienes ' + num(n) + (n === 1 ? ' suelta' : ' sueltas') : 'No tienes ninguna suelta') + '</small></li>';
    });
    return {left: todo.length, html: '<li><b>' + E(c.n) + '</b><small>' + E((c.y ? c.y + ' · ' : '') + (todo.length ? 'lleva ' + (c.p.length - todo.length) + ' de ' + c.p.length : 'es el que lleva')) + '</small>' + (todo.length ? '<ul class="part-list" style="margin-left:18px">' + todo.join('') + '</ul>' : '') + '</li>'};
  });
  return '<h3>Conjuntos que admite · ' + sets.length + '</h3><ul class="part-list">' + items.sort((a, b) => a.left - b.left).map(x => x.html).join('') + '</ul>';
}
function openDetail(kind, key) {
  const r = kind === 'inventory' ? byRef.get(key) : kind === 'variant' ? D.variants.find(x => x.id === key) : D.catalogue.find(x => x.id === key);
  if (!r) return;
  const marks = kind === 'inventory' ? healthMark(r) : kind === 'variant' ? badge(r.state) : '';
  let h = '<div class="sheet-head" data-h="' + E(r.display_house) + '"><h2 id="detail-title">' + E(r.title || r.name) + '</h2><div class="sheet-tags">' + house(r.display_house) + tag(r.nation, 'gray') + marks + '</div></div>' +
    '<div class="detail-grid">' + field('Categoría', r.category || r.piece_type) + field('Sección', r.section) + field('Fecha del modelo', r.date) + field('Lo que lleva montado', r.conjunto) + field('Familia', r.family) + '</div>' + historical(r);
  if (kind === 'inventory') {
    const ds = doubts().filter(d => d.ref === r.ref);
    h += ds.map(d => '<div class="callout warn"><b>' + E(d.tipo) + '.</b> ' + E(d.detalle) + '</div>').join('') +
      '<div class="detail-grid">' + field('Referencia / ubicación guardada', r.ref + ' · ' + r.origin) + field('Estado', r.status) + field('Identificación revisada', r.identification) +
      field('Originalidad', r.original === true ? 'Montaje original según el juego' : r.original === false ? 'Montaje no original' : 'No evaluada') + '</div>' +
      '<h3>Piezas montadas · ' + r.mounted.length + '</h3><ul class="part-list">' + (r.mounted.map(p => '<li>' + E(mountedSlot(p, r)) + ' — <b>' + E(p.name) + '</b><small>' + E(p.asset) + '</small></li>').join('') || '<li>No tiene piezas montadas registradas.</li>') + '</ul>' + setsFor(r) +
      '<div class="detail-grid">' + field('Todos los faltantes', r.missing) + field('Para ser original', r.correction) + field('Precisión de fecha', r.date_note) + field('Revisión de fotografías', r.photo_review) + field('Criterio de clasificación', r.classification_basis) + field('Notas', r.note) + '</div>' +
      (r.source_url && !(r.historical_sources || []).length ? '<a class="link" target="_blank" rel="noopener" href="' + E(r.source_url) + '">' + E(r.source_title || 'Fuente histórica') + ' ' + ICON.ext + '</a>' : '');
  } else if (kind === 'variant') {
    const refs = x => x.length ? x.join(', ') : 'Ninguno registrado';
    h += '<div class="callout">' + (r.target ? 'Opción exacta: <b>' + E(r.target.name) + '</b> · ' + E(r.target.asset) : 'Objetivo: un ejemplar completo de este modelo.') + (r.original_option === false ? '<br>El juego admite el montaje, pero esta pieza no figura entre las opciones originales del modelo.' : '') + '</div>' +
      '<div class="detail-grid">' + field('Ejemplares completos', refs(r.refs)) + field('Ejemplares dañados con esta opción', refs(r.repair_refs)) + field('Incompletos con esta opción', refs(r.incomplete_refs)) + field('Base del plan', r.plan.ref || 'Falta una base sin daño marcado') + '</div>' +
      '<h3>Todo lo que falta conseguir</h3><ul class="part-list">' + (r.plan.missing.map(g => '<li><b>' + E(slotName(g.slot)) + '</b><br>' + g.options.map(p => E(p.name) + (p.asset ? ' <small style="display:inline">' + E(p.asset) + '</small>' : '')).join(' <span class="ref" style="display:inline">o bien</span> ') + '</li>').join('') || '<li>Sin piezas adicionales por conseguir para este plan.</li>') + '</ul>' +
      '<h3>Repuestos que ya tienes</h3><ul class="part-list">' + (r.plan.available.map(g => '<li>' + E(slotName(g.slot)) + '<br>' + g.available.map(p => '<b>' + E(p.name) + '</b><small>' + E(p.refs.join(', ')) + '</small>').join('') + '</li>').join('') || '<li>Este plan no necesita repuestos sueltos.</li>') + '</ul>' +
      '<p class="note">' + E(D.meta.buildable_method) + '</p>';
  } else {
    const owned = r.refs.map(ref => byRef.get(ref)).filter(Boolean);
    h += '<h3>Ejemplares registrados · ' + owned.length + '</h3><ul class="part-list">' + (owned.map(i => '<li><button class="row-title" data-detail="inventory" data-key="' + E(i.ref) + '"><strong>' + E(i.ref) + ' · ' + E(i.name) + '</strong></button><small>' + E(i.health_label) + ' · ' + E(variantHint(i)) + '</small></li>').join('') || '<li>Este modelo no figura en los guardados analizados.</li>') + '</ul>';
  }
  if (kind !== 'variant') h += provenance(kind === 'inventory' ? String(r.class || '').split(' ').pop() : r.id);
  h += '<div class="detail-actions"><button class="btn" data-query="' + E(r.name) + '" data-target="collection">Buscar en mi colección</button><button class="btn" data-query="' + E(r.name) + '" data-target="missing">Ver lo que falta</button></div>';
  $('detail-content').innerHTML = h;
  if (!$('detail-dialog').open) $('detail-dialog').showModal();
  $('detail-dialog').scrollTop = 0;
}

/* ---------- Series: la vitrina de medallas ---------- */
const MEDALS = [['', 'Sin medalla'], ['bronze', 'Bronce'], ['silver', 'Plata'], ['gold', 'Oro']];
const SET_STATE = {good: ['En buen estado', 'complete'], repair: ['La tienes, falta arreglarla o completarla', 'incomplete'], missing: ['No la tienes', 'missing']};
const nextMedal = s => 'n' in s ? (s.to_next ? (s.to_next === 1 ? 'Falta 1' : 'Faltan ' + s.to_next) + ' para ' + MEDALS[s.medal + 1][1].toLowerCase() : 'Al completo') : s.to_next ? (s.to_next === 1 ? 'Falta 1' : 'Faltan ' + s.to_next) + ' para ' + MEDALS[s.good + s.to_next >= s.total ? 3 : (s.good + s.to_next) * 4 >= s.total * 3 ? 2 : 1][1].toLowerCase() : 'Serie completa';
function medal(s) {
  if ('n' in s) s = {...s, good: s.n, total: s.n + s.to_next}; // piezas devueltas: cuentan hacia la medalla siguiente
  const [cls, name] = MEDALS[s.medal];
  return '<button class="medal ' + cls + '" ' + ('n' in s ? 'data-go="diary"' : 'data-set="' + E(s.title) + '"') + '><svg viewBox="0 0 80 100" aria-hidden="true"><path class="ribbon" d="M24 2h32v30L40 42 24 32z"/><path class="stripe" d="M36 2h8v37.5L40 42l-4-2.5z"/><circle class="rim" cx="40" cy="66" r="31"/><circle class="face" cx="40" cy="66" r="25"/></svg>' +
    '<b aria-hidden="true">' + s.good + '<i>/' + s.total + '</i></b><strong>' + E(s.title) + '</strong><small><span class="sr">' + name + ', ' + s.good + ' de ' + s.total + '. </span>' + E(nextMedal(s)) + '</small></button>';
}
function renderSeries() {
  const s = D.series, groups = [...new Set(s.sets.map(x => x.group))], n = m => s.sets.filter(x => x.medal === m).length;
  const close = s.sets.filter(x => x.to_next === 1).length;
  $('main').innerHTML = heading('Series y medallas', 'Bronce con la mitad de la serie, plata con tres cuartos y oro con todas. Sólo cuentan los objetos enteros y sin daño.') +
    '<section class="rank"><div><h2>' + E(s.rank) + '</h2><p>' + num(s.points) + ' puntos: ' + n(3) + ' de oro, ' + n(2) + ' de plata y ' + n(1) + ' de bronce' + (s.gifts.n ? ', y ' + plural(s.gifts.n, 'pieza devuelta', 'piezas devueltas') + ' a su familia' : '') + (close ? '. Tienes ' + close + (close === 1 ? ' medalla' : ' medallas') + ' a una sola pieza.' : '.') + '</p></div>' +
    (s.next ? '<div class="rank-next"><progress max="' + (s.next.points - s.from) + '" value="' + (s.points - s.from) + '" aria-label="Progreso hasta ' + E(s.next.rank) + '"></progress><span>' + num(s.next.points - s.points) + ' puntos para ' + E(s.next.rank) + '</span></div>' : '') + '</section>' +
    groups.map(g => { const sets = s.sets.filter(x => x.group === g).sort((a, b) => b.medal - a.medal || b.good / b.total - a.good / a.total);
      return '<section class="case"><header><h2>' + E(g) + '</h2><span>' + sets.filter(x => x.medal).length + ' de ' + sets.length + ' con medalla</span></header><div class="shelves">' + sets.map(medal).join('') + '</div></section>'; }).join('') +
    '<section class="case"><header><h2>Expediciones</h2><span>' + (s.gifts.n ? plural(s.gifts.n, 'pieza devuelta', 'piezas devueltas') : 'Aún no has devuelto ninguna') + '</span></header><div class="shelves">' + medal(s.gifts) + '</div></section>' +
    '<p class="note">La medalla sigue a la colección: si vendes o rompes una pieza, la serie baja. Oro vale 3 puntos, plata 2 y bronce 1; cada pieza mandada a su familia, 1 más. A más rango, mejores piezas aparecen en las expediciones. En el juego, el rango sube la exigencia de los retos.</p>';
}
function openSet(title) {
  const s = D.series.sets.find(x => x.title === title); if (!s) return;
  $('detail-content').innerHTML = '<div class="sheet-head"><h2 id="detail-title">' + E(s.title) + '</h2><div class="sheet-tags">' + tag(s.good + ' de ' + s.total) + tag(MEDALS[s.medal][1], 'gray') + tag(nextMedal(s), 'gray') + '</div></div>' +
    ['missing', 'repair', 'good'].map(k => { const ms = s.models.filter(m => m.state === k); return ms.length ? '<h3>' + SET_STATE[k][0] + ' · ' + ms.length + '</h3><div class="set-models">' + ms.map(m => '<button class="opt ' + SET_STATE[k][1] + '" data-detail="catalogue" data-key="' + E(m.id) + '">' + (k === 'good' ? ICON.check : '') + E(m.name) + '</button>').join('') + '</div>' : ''; }).join('');
  if (!$('detail-dialog').open) $('detail-dialog').showModal();
  $('detail-dialog').scrollTop = 0;
}

/* ---------- Diario de excavación ---------- */
const euros = c => (c / 100).toLocaleString('es-ES', {style: 'currency', currency: 'EUR', maximumFractionDigits: c < 1000 ? 2 : 0, useGrouping: 'always'});
const plural = (n, one, many) => num(n) + ' ' + (n === 1 ? one : many);
const chapterOf = v => D.expediciones.stories.flatMap(s => s.chapters.filter(c => c.visit === v.id).map(c => s.title + ', capítulo ' + c.n)).join(' · ');
function story(s) {
  return '<article class="story"><h3>' + E(s.title) + '</h3><ol>' + s.chapters.map(c => '<li value="' + c.n + '"><p>' + E(c.text) + '</p><small>' + E(c.piece) + ', en ' + E(c.map) + ' el ' + E(fmtDate(new Date(c.visit * 1000).toISOString())) + '</small></li>').join('') + '</ol>' +
    '<p class="end">' + (s.end ? E(s.end) : 'La historia sigue. El próximo capítulo te espera excavando.') + '</p>' +
    (s.thanks ? '<blockquote class="thanks"><p>' + E(s.thanks[0]) + '</p><footer>La familia, al recibir la pieza. ' + (s.thanks[1] ? 'Te mandaron ' + euros(s.thanks[1]) + '.' : 'No podían pagarte.') + '</footer></blockquote>' : '') + '</article>';
}
function outing(v) {
  const d = new Date(v.id * 1000), best = v.items[0], fresh = v.items.filter(i => i.new).length;
  const marks = (v.record ? stamp('Récord en ' + v.map, 'green') : '') + (fresh ? tag(plural(fresh, 'nuevo', 'nuevos')) : '') + (v.retos.length ? tag(plural(v.retos.length, 'reto', 'retos'), 'blue') : '') +
    (chapterOf(v) ? tag(chapterOf(v), 'amber') : '') + (v.letter ? v.letter.ok ? tag('Carta resuelta', 'amber') : tag('Carta sin resolver', 'gray') : '');
  const chip = i => { const c = 'opt ' + (i.broken ? 'repair' : i.new ? 'complete' : 'missing'), t = E(i.name) + ' <i>' + euros(i.price) + '</i>';
    return i.id ? '<button class="' + c + '" data-detail="catalogue" data-key="' + E(i.id) + '">' + t + '</button>' : '<span class="' + c + '">' + t + '</span>'; };
  return '<details class="outing" id="salida-' + v.id + '"><summary><time datetime="' + d.toISOString() + '"><b>' + d.getDate() + '</b>' + E(d.toLocaleDateString('es-ES', {month: 'short', year: 'numeric'})) + '</time>' +
    '<div><h3>' + E(v.map) + ' <small>' + E(v.country) + '</small></h3><p>' + plural(v.items.length, 'objeto', 'objetos') + ' en ' + v.minutes + ' min, por valor de ' + euros(v.value) + '</p><div class="marks">' + marks + '<span class="link more">Ver lo que sacaste</span></div></div>' +
    '<p class="best">Lo más valioso<b>' + E(best.name) + '</b>' + euros(best.price) + '</p></summary><div class="haul">' +
    (v.letter ? '<p>' + (v.letter.ok ? 'La carta antigua hablaba de <b>' + E(v.letter.name) + '</b>, y la encontraste.' : 'La carta antigua hablaba de <b>' + E(v.letter.name) + '</b>. Se quedó enterrada.') + '</p>' : '') +
    (v.retos.length ? '<p>Retos cumplidos: ' + v.retos.map(E).join(' · ') + '.</p>' : '') +
    '<div class="set-models">' + v.items.map(chip).join('') + '</div><p class="note">Verde: no lo tenías ese día. Rojo: irreparable. De ' + num(v.total) + ' enterrados.</p></div></details>';
}
// Un hueco por día de juego: qué mapa pisaste y lo mejor que salió.
function calendar(vs) {
  const last = Math.max(...vs.map(v => v.dia || 1)), cells = [];
  for (let d = 1; d <= last; d++) {
    const x = vs.filter(v => (v.dia || 1) === d), best = x.flatMap(v => v.items).sort((a, b) => b.price - a.price)[0];
    cells.push(best ? '<li><button data-dia="' + x[x.length - 1].id + '"><b>Día ' + d + '</b><span>' + E([...new Set(x.map(v => v.map))].join(', ')) + '</span><strong>' + E(best.name) + '</strong><small>' + euros(best.price) + ' · ' + plural(x.reduce((t, v) => t + v.items.length, 0), 'objeto', 'objetos') + '</small></button></li>'
      : '<li class="rest"><b>Día ' + d + '</b><span>Sin excavar</span></li>');
  }
  return '<section class="calendar"><h2>Días jugados</h2><ol>' + cells.join('') + '</ol></section>';
}
// La gran expedición: solo lo ya descubierto; lo que falta se cuenta, no se enseña.
function bigStory(g) {
  const left = g.total - g.chapters.length;
  return '<div class="section-heading"><h2>Gran expedición</h2><span class="note">' + g.chapters.length + ' de ' + g.total + ' capítulos. Cada uno llega por carta al buzón de la casa de Estonia.</span></div>' +
    '<div class="stories"><article class="story"><h3>' + E(g.title) + '</h3><ol>' + g.chapters.map(c => '<li value="' + c.n + '"><p>' + E(c.letter) + '</p><p>' + E(c.after) + '</p><small>' + E(c.piece) + ', en ' + E(c.map) + ' el ' + E(fmtDate(new Date(c.visit * 1000).toISOString())) + '</small></li>').join('') + '</ol>' +
    '<p class="end">' + (g.end ? E(g.end) : g.chapters.length ? (left === 1 ? 'Queda un capítulo.' : 'Quedan ' + left + ' capítulos.') : 'La primera carta te espera en el buzón.') + '</p></article></div>';
}
function paper(p, i) {
  return '<details class="paper"' + (i ? '' : ' open') + '><summary>N.º ' + p.n + ' · día ' + p.dia + '<b>' + E(p.title) + '</b></summary><article><header>Metsa Sõnumid<small>El periódico del bosque</small></header>' +
    '<h3>' + E(p.title) + '</h3><p class="lead">' + E(p.lead) + '</p><div class="cols"><p>' + E(p.body) + '</p>' + p.news.map(([h, t]) => '<section><h4>' + E(h) + '</h4><p>' + E(t) + '</p></section>').join('') + '</div></article></details>';
}
function renderDiary() {
  const vs = D.diario, head = heading('Diario de excavación', 'Cada salida queda apuntada con lo que desenterraste, aunque luego lo vendieras o lo dejaras allí.');
  if (!vs.length) { $('main').innerHTML = head + '<div class="empty"><h2>Aún no hay ninguna salida apuntada</h2><p>Ve a excavar con el mod instalado. Al cerrar Osta, la visita aparecerá aquí.</p></div>'; return; }
  const maps = [...new Set(vs.map(v => v.map))].map(m => { const x = vs.filter(v => v.map === m); return {m, n: x.length, dug: x.reduce((t, v) => t + v.items.length, 0), best: Math.max(...x.map(v => v.items.length)), value: Math.max(...x.map(v => v.value)), top: x.flatMap(v => v.items).sort((a, b) => b.price - a.price)[0]}; }).sort((a, b) => b.n - a.n || cmp(a.m, b.m));
  $('main').innerHTML = head + calendar(vs) + '<div class="section-heading"><h2>Salidas</h2></div>' + vs.map(outing).join('') +
    (D.periodicos?.length ? '<div class="section-heading"><h2>Periódicos</h2><span class="note">Uno cada siete días de juego.</span></div>' + D.periodicos.map(paper).join('') : '') + (D.gran ? bigStory(D.gran) : '') +
    (D.expediciones.stories.length ? '<div class="section-heading"><h2>Expediciones</h2><span class="note">' + D.expediciones.done + ' de ' + D.expediciones.total + ' completadas. Son historias inventadas y ninguna se repite.</span></div><div class="stories">' + D.expediciones.stories.map(story).join('') + '</div>' : '') +
    '<div class="section-heading"><h2>Tus marcas por mapa</h2></div><div class="records"><table><thead><tr><th>Mapa</th><th>Salidas</th><th>Desenterrados</th><th>Más en una visita</th><th>Mayor valor</th><th>Mejor pieza</th></tr></thead><tbody>' +
    maps.map(r => '<tr><td><b>' + E(r.m) + '</b></td><td>' + num(r.n) + '</td><td>' + num(r.dug) + '</td><td>' + num(r.best) + '</td><td>' + euros(r.value) + '</td><td>' + E(r.top.name) + ' · ' + euros(r.top.price) + '</td></tr>').join('') + '</tbody></table></div>' +
    '<p class="note">Los precios son los que el juego daba a cada pieza tal y como estaba enterrada.</p>';
}

/* ---------- Oficio y estadísticas ---------- */
// Barras de un solo color con su número al lado: se comparan largos, no colores. rows: [nombre, valor, texto, aclaración]
function bars(title, note, rows) {
  const top = Math.max(1, ...rows.map(r => r[1]));
  return '<section class="bars"><h2>' + E(title) + '</h2><p class="note">' + E(note) + '</p><ul>' + rows.map(([n, v, t, more]) =>
    '<li title="' + E(n + ': ' + t + (more ? ' · ' + more : '')) + '"><span>' + E(n) + '</span><i style="--w:' + (100 * v / top).toFixed(1) + '%"></i><b>' + E(t) + '</b>' + (more ? '<small>' + E(more) + '</small>' : '') + '</li>').join('') + '</ul></section>';
}
function trade(o) {
  const done = o.nivel >= o.maximo, next = o.titulos.find(t => t.nivel > o.nivel);
  return '<section class="trade"><div class="rank"><strong>' + o.nivel + '</strong><div><h2>' + E(o.titulo) + '</h2><p>' + num(o.xp) + ' puntos en total</p></div></div>' +
    '<div class="progress" role="progressbar" aria-label="Hacia el siguiente nivel" aria-valuemin="0" aria-valuemax="' + o.pide + '" aria-valuenow="' + (done ? o.pide : o.lleva) + '"><i style="--w:' + (done ? 100 : 100 * o.lleva / o.pide).toFixed(1) + '%"></i></div>' +
    '<p>' + (done ? 'Has llegado al último nivel.' : 'Faltan ' + num(o.pide - o.lleva) + ' puntos para el nivel ' + (o.nivel + 1) + (next ? '. El próximo título, <b>' + E(next.nombre) + '</b>, llega en el ' + next.nivel : '') + '.') + '</p>' +
    '<ol class="ladder">' + o.titulos.map(t => '<li class="' + (t.nombre === o.titulo ? 'now' : t.nivel <= o.nivel ? 'past' : '') + '"' + (t.nombre === o.titulo ? ' aria-current="true"' : '') + '><b>' + t.nivel + '</b><span>' + E(t.nombre) + '</span><small>' + num(t.puntos) + ' puntos</small></li>').join('') + '</ol>' +
    '<p class="note">Cada objeto da entre 5 y 25 puntos según lo que valga; 20 más si no lo tenías y la mitad si sale roto. Los retos dan 15, las cartas 40, cada capítulo de una expedición 60 y cada entrega a una familia 100. Es solo por orgullo: no da ventajas en el juego.</p></section>';
}
function feats(l) {
  const won = l.lista.filter(x => x.cuando).sort((a, b) => b.cuando - a.cuando), open = l.lista.filter(x => !x.cuando && !x.secreto), hidden = l.lista.length - won.length - open.length;
  const row = x => '<li class="' + (x.cuando ? 'won' : '') + '"><b>' + E(x.nombre) + '</b><span>' + E(x.texto) + '</span><small>' + (x.cuando ? E(new Date(x.cuando * 1000).toLocaleDateString('es-ES', {day: 'numeric', month: 'long', year: 'numeric'})) + (x.secreto ? ' · era secreto' : '') : 'Por conseguir') + '</small></li>';
  return bars('Especialidades', 'Suben con lo que desentierras de cada tipo', l.especialidades.map(s => [s.nombre, s.puntos, s.rango, s.de + ' · ' + num(s.puntos) + (s.pide ? ' de ' + num(s.pide) : '') + ' puntos'])) +
    '<div class="section-heading"><h2>Logros</h2><span class="note">' + l.ganados + ' de ' + l.total + (hidden ? '. Hay ' + plural(hidden, 'secreto', 'secretos') + ' por descubrir' : '') + '.</span></div><ul class="feats">' + won.map(row).join('') + open.map(row).join('') + '</ul>';
}
/* ---------- Libro de cuentas ---------- */
const eur2 = c => (c / 100).toLocaleString('es-ES', {style: 'currency', currency: 'EUR', useGrouping: 'always'});
const when = (t, long) => new Date(t * 1000).toLocaleString('es-ES', {day: 'numeric', month: long ? 'long' : 'short', hour: '2-digit', minute: '2-digit'});
function renderAccounts() {
  const C = D.cuentas || {linea: [], conceptos: [], apuntes: []}, L = C.linea;
  if (!L.length) { $('main').innerHTML = heading('Libro de cuentas', 'Todavía no hay ningún saldo apuntado.'); return; }
  const last = L[L.length - 1], top = L.reduce((a, b) => b[1] > a[1] ? b : a), inn = C.conceptos.reduce((t, r) => t + r[1], 0), out = C.conceptos.reduce((t, r) => t + r[2], 0);
  const box = (v, label, note) => '<div class="sum"><strong>' + v + '</strong><span>' + label + '</span><small>' + note + '</small></div>';
  const gains = C.conceptos.filter(r => r[1]).sort((a, b) => b[1] - a[1]), costs = C.conceptos.filter(r => r[2]).sort((a, b) => b[2] - a[2]);
  $('main').innerHTML = heading('Libro de cuentas', 'Lo que tienes, lo que entra y lo que sale. En el juego lo abres con la G.') +
    '<div class="purse">' + box(E(eur2(last[1])), 'Saldo', when(last[0], true)) + box(E(eur2(top[1])), 'Lo más que has tenido', when(top[0], true)) +
      (C.apuntes.length ? box(E(eur2(inn)), 'Ha entrado', 'desde que hay libro') + box(E(eur2(out)), 'Ha salido', 'desde que hay libro') : '') + '</div>' +
    '<section class="panel"><h2>Cómo ha ido el saldo</h2><div class="balance" id="line" tabindex="0" role="img" aria-label="Saldo de ' + E(eur2(L[0][1])) + ' a ' + E(eur2(last[1])) + '; máximo, ' + E(eur2(top[1])) + '"></div>' +
      '<details><summary>Ver los números</summary><table class="book"><thead><tr><th>Cuándo</th><th>Saldo</th><th>Cambio</th></tr></thead><tbody>' + L.map((p, i) => '<tr><td>' + E(when(p[0], true)) + '</td><td>' + E(eur2(p[1])) + '</td><td>' + (i && p[1] !== L[i - 1][1] ? E((p[1] > L[i - 1][1] ? '+' : '−') + eur2(Math.abs(p[1] - L[i - 1][1]))) : '') + '</td></tr>').reverse().join('') + '</tbody></table></details></section>' +
    (gains.length || costs.length ? '<div class="stats">' + (gains.length ? bars('De dónde entra', 'Desde que el juego lleva el libro', gains.map(r => [r[0], r[1], eur2(r[1])])) : '') + (costs.length ? bars('En qué se va', 'Desde que el juego lleva el libro', costs.map(r => [r[0], r[2], eur2(r[2])])) : '') + '</div>' : '') +
    (C.apuntes.length ? '<section class="panel"><h2>Últimos apuntes</h2><table class="book"><thead><tr><th>Cuándo</th><th>Concepto</th><th>Importe</th><th>Saldo</th></tr></thead><tbody>' + C.apuntes.slice(0, 60).map(r => '<tr><td>' + E(when(r[0])) + '</td><td>' + E(r[5]) + (r[6] ? ' · ' + E(r[6]) : '') + '<small>' + E(r[1]) + ' · día ' + r[2] + '</small></td><td class="' + (r[3] < 0 ? 'out' : 'in') + '">' + E((r[3] < 0 ? '−' : '+') + eur2(Math.abs(r[3]))) + '</td><td>' + E(eur2(r[4])) + '</td></tr>').join('') + '</tbody></table></section>'
      : '<div class="callout"><b>Los apuntes empiezan con la próxima partida.</b> Hasta ahora solo se guardaba el saldo; desde la 1.38 el juego anota cada compra, venta y viaje.</div>');
  drawLine(L);
}
function drawLine(L) {
  const el = $('line'), W = Math.max(300, el.clientWidth), H = W < 560 ? 220 : 280, m = {t: 14, r: 14, b: 30, l: 58}, t0 = L[0][0], t1 = Math.max(t0 + 1, L[L.length - 1][0]);
  const raw = Math.max(...L.map(p => p[1])) / 4, mag = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(k => k * mag).find(k => k >= raw), max = step * 4;
  const x = t => m.l + (W - m.l - m.r) * (t - t0) / (t1 - t0), y = v => m.t + (H - m.t - m.b) * (1 - v / max);
  const path = L.map((p, i) => (i ? 'H' + x(p[0]).toFixed(1) + 'V' : 'M' + x(p[0]).toFixed(1) + ',') + y(p[1]).toFixed(1)).join('');
  const days = []; for (let d = new Date(t0 * 1000), k = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1); k / 1000 < t1; k = new Date(k.getFullYear(), k.getMonth(), k.getDate() + 1)) days.push(k);
  const every = Math.ceil(days.length / Math.floor((W - m.l) / 74));
  el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" height="' + H + '" aria-hidden="true">' + [0, 1, 2, 3, 4].map(i => '<line class="grid" x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + y(i * step) + '" y2="' + y(i * step) + '"/><text x="' + (m.l - 9) + '" y="' + (y(i * step) + 4) + '" text-anchor="end">' + E(num(i * step / 100)) + ' €</text>').join('') +
    days.filter((_, i) => i % every === 0).map(d => '<text x="' + x(d / 1000) + '" y="' + (H - 8) + '" text-anchor="middle">' + E(d.toLocaleDateString('es-ES', {day: 'numeric', month: 'short'})) + '</text>').join('') +
    '<path d="' + path + '"/><line class="cross" y1="' + m.t + '" y2="' + (H - m.b) + '" hidden/><circle r="4.5" cx="' + x(t1) + '" cy="' + y(L[L.length - 1][1]) + '"/></svg><div class="tip" hidden></div>';
  const cross = el.querySelector('.cross'), dot = el.querySelector('circle'), tip = el.querySelector('.tip'); let at = L.length - 1;
  const show = i => { at = i; const p = L[i], px = x(p[0]); cross.removeAttribute('hidden'); cross.setAttribute('x1', px); cross.setAttribute('x2', px); dot.setAttribute('cx', px); dot.setAttribute('cy', y(p[1])); tip.hidden = false; tip.innerHTML = '<b>' + E(eur2(p[1])) + '</b>' + E(when(p[0], true)); tip.style.left = Math.min(W - tip.offsetWidth - 4, Math.max(4, px - tip.offsetWidth / 2)) + 'px'; };
  const hide = () => { cross.setAttribute('hidden', ''); tip.hidden = true; dot.setAttribute('cx', x(t1)); dot.setAttribute('cy', y(L[L.length - 1][1])); };
  el.onpointermove = e => { const t = t0 + (e.clientX - el.getBoundingClientRect().left - m.l) / (W - m.l - m.r) * (t1 - t0); let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++; show(i); };
  el.onpointerleave = hide; el.onblur = hide; el.onfocus = () => show(at);
  el.onkeydown = e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); show(Math.max(0, Math.min(L.length - 1, at + (e.key === 'ArrowLeft' ? -1 : 1)))); } };
}
let lineWidth = innerWidth;
addEventListener('resize', () => { if (innerWidth !== lineWidth && D && view === 'accounts' && $('line')) { lineWidth = innerWidth; drawLine(D.cuentas.linea); } });

function renderStats() {
  const I = D.inventory, vs = D.diario, share = n => Math.round(100 * n / I.length) + ' %', count = (list, key) => { const m = new Map(); for (const r of list) { const k = key(r); if (k != null) m.set(k, (m.get(k) || 0) + 1); } return [...m]; };
  const vague = new Set(['Por confirmar', 'Compatibilidad compartida']), known = I.filter(r => !vague.has(r.nation));
  const nations = count(known, r => r.nation).sort((a, b) => b[1] - a[1] || cmp(a[0], b[0])), first = nations.slice(0, 9), rest = nations.slice(9);
  if (rest.length) first.push(['Otros ' + rest.length, rest.reduce((t, r) => t + r[1], 0), rest.map(r => r[0]).join(', ')]);
  const dated = I.filter(r => Number(r.year)), decade = y => y < 1900 ? 'Antes de 1900' : 'Años ' + (y < 2000 ? Math.floor(y / 10) % 10 * 10 || '1900' : '2000 o más');
  const ages = count(dated, r => decade(Number(r.year))).sort((a, b) => Math.min(...dated.filter(r => decade(Number(r.year)) === a[0]).map(r => r.year)) - Math.min(...dated.filter(r => decade(Number(r.year)) === b[0]).map(r => r.year)));
  const maps = [...new Set(vs.map(v => v.map))].map(m => { const x = vs.filter(v => v.map === m), n = x.reduce((t, v) => t + v.items.length, 0), min = x.reduce((t, v) => t + v.minutes, 0); return {m, out: x.length, per: n / x.length, hour: x.reduce((t, v) => t + v.value, 0) * 60 / Math.max(1, min)}; }).sort((a, b) => b.per - a.per);
  const trips = vs.slice(0, 15).reverse(), old = dated.filter(r => r.health_group === 'good').sort((a, b) => a.year - b.year || cmp(a.name, b.name)).filter((r, i, l) => l.findIndex(x => x.name === r.name) === i).slice(0, 6);
  const best = vs.flatMap(v => v.items.map(i => ({...i, map: v.map, dia: v.dia}))).sort((a, b) => b.price - a.price).slice(0, 6);
  const top = (title, rows) => '<section class="panel"><h2>' + title + '</h2><ul class="ledger">' + rows.join('') + '</ul></section>';
  $('main').innerHTML = heading('Oficio y estadísticas', 'Tu nivel de excavador, que también ves en el juego con F6, y lo que dicen los números de la colección.') + trade(D.oficio) +
    (D.logros ? feats(D.logros) : '') + '<div class="section-heading"><h2>Estadísticas</h2></div><div class="stats">' + bars('De qué país es', num(known.length) + ' de ' + num(I.length) + ' objetos tienen país asignado', first.map(([n, v, more]) => [n, v, num(v), more || share(v)])) +
    bars('De qué época es', num(dated.length) + ' de ' + num(I.length) + ' objetos tienen fecha', ages.map(([n, v]) => [n, v, num(v), share(v)])) +
    (vs.length ? bars('Qué mapa te da más', 'Media de objetos por salida', maps.map(r => [r.m, r.per, r.per.toLocaleString('es-ES', {maximumFractionDigits: 1}), plural(r.out, 'salida', 'salidas') + ' · ' + euros(r.hour) + ' por hora'])) +
      bars('Tus últimas salidas', 'Objetos desenterrados, de la más antigua a la más reciente', trips.map(v => { const d = new Date(v.id * 1000); return [d.toLocaleDateString('es-ES', {day: 'numeric', month: 'short'}) + ' · ' + v.map, v.items.length, num(v.items.length), euros(v.value) + ' en ' + v.minutes + ' min']; })) : '') + '</div>' +
    '<div class="next">' + top('Lo más antiguo, en buen estado', old.map(r => '<li><div><button class="row-title" data-detail="inventory" data-key="' + E(r.ref) + '"><strong>' + E(r.name) + '</strong></button><small>' + E(r.nation) + '</small></div><b>' + E(r.year) + '</b></li>')) +
    (best.length ? top('Lo más valioso que has desenterrado', best.map(i => '<li><div>' + (i.id ? '<button class="row-title" data-detail="catalogue" data-key="' + E(i.id) + '"><strong>' + E(i.name) + '</strong></button>' : '<strong>' + E(i.name) + '</strong>') + '<small>' + E(i.map) + ', día ' + i.dia + '</small></div><b>' + euros(i.price) + '</b></li>')) : '') + '</div>';
}
// De dónde salió: el juego no distingue dos objetos iguales, así que va por modelo.
function provenance(id) {
  const x = D.diario.flatMap(v => v.items.filter(i => i.id === id).map(i => [v, i])); if (!x.length) return '';
  return '<h3>Procedencia · ' + plural(x.length, 'desenterrado', 'desenterrados') + '</h3><ul class="part-list">' + x.slice(0, 8).map(([v, i]) => '<li><b>' + E(v.map) + '</b>, día ' + v.dia + (i.como ? ', ' + E(i.como) : '') + '<small>' + E(fmtDate(new Date(v.id * 1000).toISOString())) + ' · ' + euros(i.price) + (i.broken ? ' · salió roto' : '') + '</small></li>').join('') + '</ul>' +
    '<p class="note">El juego no distingue dos objetos iguales: aquí están todos los de este modelo que has sacado desde el ' + E(fmtDate(new Date(Math.min(...D.diario.map(v => v.id)) * 1000).toISOString())) + ', cuando empezó el diario.</p>';
}

/* ---------- Fotos y dudas ---------- */
function renderPhotos() {
  const pending = D.photos.filter(p => !p.reviewed).sort((a, b) => a.priority - b.priority || cmp(a.id, b.id));
  const ds = doubts();
  $('main').innerHTML = heading('Fotos y dudas', 'Las fotos confirman o corrigen fechas, procedencias y variantes. Las dudas del lector son casos que no se deciden automáticamente: se muestran aquí hasta revisarlos.') +
    '<div class="section-heading" style="margin-top:8px"><h2>Dudas del lector · ' + ds.length + '</h2><span class="note">Lo que no cuadra no se inventa</span></div>' +
    (ds.length ? '<div class="doubts">' + ds.map(d => '<div class="doubt">' + stamp(d.tipo, 'amber') + '<p>' + E(d.detalle) + '</p>' + (d.ref ? '<button class="link" data-detail="inventory" data-key="' + E(d.ref) + '">Abrir ficha</button>' : '<span></span>') + '</div>').join('') + '</div>'
      : '<p class="subtitle">No hay dudas pendientes del lector.</p>') +
    '<div class="section-heading"><h2>' + pending.length + ' grupos de fotos pendientes</h2><span class="note">Empieza por los prioritarios</span></div>' +
    '<div class="callout">Un ejemplar por modelo suele bastar. Indica su nombre o referencia y procura que ocupe buena parte de la captura. Las fotos pueden precisar una variante; no garantizan un año de fabricación si el juego no reproduce sus marcajes.</div>' +
    '<div class="photo-grid">' + pending.map(p => '<article class="photo-card"><header><span class="label">' + E(p.id) + '</span>' + (p.priority === 1 ? stamp('Prioritaria') : p.priority === 2 ? tag('Segunda tanda', 'amber') : tag('Opcional', 'gray')) + '</header><h3>' + E(p.title) + '</h3><p class="refs">' + E(p.refs.join(', ') || 'Sin ejemplares en los guardados actuales') + '</p><p>' + E(p.why) + '</p><p><b>Fotos útiles:</b> ' + E(p.views) + '</p><button class="btn" data-query="' + E(p.names[0]) + '" data-target="catalogue">Localizar modelo ' + ICON.arrow + '</button></article>').join('') + '</div>' +
    '<div class="section-heading"><h2>Ya revisado contigo</h2></div><div class="received">' + REVIEWED.map(plate).join('') + '</div>';
}

/* ---------- Datos y actualizaciones ---------- */
function renderUpdates() {
  const m = D.meta, last = m.autosync && m.autosync.last_scan;
  $('main').innerHTML = heading('Datos y actualizaciones', 'De dónde salen los datos, cuándo se actualizan y qué significa cada estado.', '<button class="btn" id="download-json">' + ICON.down + 'Descargar datos actuales</button>') +
    '<div class="method-grid"><section class="panel"><h2>' + E(m.revision) + '</h2><ul>' +
    HOUSES.map(([h]) => '<li>' + house(h) + ' · guardado del ' + E(fmtDate(m.snapshot_dates[h])) + '.</li>').join('') +
    '<li>Build del juego analizada: ' + E(m.build) + '.</li><li>' + num(m.native_validated) + ' clases del juego contrastadas; ' + num(m.catalogue_count) + ' modelos y objetos incluidos.</li>' +
    (last ? '<li>Última lectura: ' + E(fmtDateTime(last)) + '.</li>' : '') + '<li>Huella de los datos: <code>' + E(m.dataset_hash) + '</code>.</li></ul><p>' + E(m.scope) + '</p></section>' +
    '<section class="panel"><h2>Al abrir y al cerrar el juego</h2><ol><li>Guarda la partida después de adquirir, reparar o cambiar piezas.</li><li>Al abrir Osta y al cerrarlo, el actualizador de tu PC lee Estonia, Francia y Afganistán.</li><li>Si los datos cambian, publica una revisión nueva aquí en uno o dos minutos. Si no cambian, no publica nada.</li></ol><p>' + E(m.update_method) + '</p><p>La página busca revisiones nuevas al volver a ella y al pulsar «Actualizar». <a class="link" href="' + REPO_URL + '/commits/main" target="_blank" rel="noopener">Historial de revisiones ' + ICON.ext + '</a></p></section>' +
    '<section class="panel"><h2>Qué cuenta como conseguido</h2><p>Debe existir un conjunto completo, sin daño marcado y con la opción exacta montada. Tener la pieza suelta, el cuerpo incompleto o un ejemplar dañado no lo marca como conseguido.</p><p>' + E(m.variant_method) + '</p></section>' +
    '<section class="panel"><h2>Piezas y originalidad</h2><p>' + E(m.buildable_method) + '</p><p>La originalidad procede de las comprobaciones del juego. Las fechas son referencias de modelo o configuración, no certificados de fabricación. País o nación describe la atribución de la familia, no la procedencia real de un ejemplar.</p><p>«Irrecuperable» conserva la marca del guardado: no promete que el juego permita recuperarlo.</p></section></div>' +
    '<details class="unresolved"><summary>' + m.unresolved_assets.length + ' entradas técnicas del catálogo sin confirmar · no se cuentan como faltantes</summary><p>Rutas que no resolvieron una clase utilizable durante la inspección. Incluyen nombres internos o antiguos; no se presupone que sean objetos obtenibles.</p><ul>' + m.unresolved_assets.map(a => '<li>' + E(typeof a === 'string' ? a : a.asset) + '</li>').join('') + '</ul></details>' +
    '<section class="panel install"><h2>Llévala en el móvil</h2><p>Se instala como una aplicación, con su icono, y sin conexión te enseña los últimos datos que cargó.</p>' + (install ? '<button class="btn primary" id="install">Instalar ahora</button>' : '<ul><li><b>Android, con Chrome:</b> menú de los tres puntos y «Añadir a pantalla de inicio» o «Instalar aplicación».</li><li><b>iPhone, con Safari:</b> botón de compartir y «Añadir a pantalla de inicio».</li></ul>') + '</section>' +
    '<div class="status"><b>Visibilidad.</b> Esta web es pública (GitHub Pages) pero no se indexa en buscadores. Sus datos son una colección dentro de un videojuego.</div>';
  if ($('install')) $('install').onclick = async () => { install.prompt(); await install.userChoice; install = null; renderUpdates(); };
  $('download-json').onclick = () => download('osta-coleccion-datos.json', JSON.stringify(D, null, 2), 'application/json');
}

/* ---------- Utilidades ---------- */
function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], {type})), a = document.createElement('a');
  a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function exportRows() {
  const cell = s => '"' + String(s ?? '').replace(/"/g, '""') + '"';
  const header = ['Objeto / objetivo', 'Referencia', 'País / nación', 'Casa recomendada', 'Ubicación guardada', 'Sección', 'Estado', 'Piezas / faltantes'];
  const data = [header, ...rows.map(r => [r.title || r.name, r.ref || (r.refs || []).join(', '), r.nation, r.display_house, r.origin || '', r.section,
    r.state ? STATES[r.state] : r.health_label || (r.good + ' en buen estado'), r.plan ? r.plan.missing.map(gapText).join('; ') : (r.mounted || []).map(p => p.name).join('; ')])];
  download('osta-' + view + '.csv', '﻿' + data.map(l => l.map(cell).join(';')).join('\r\n'), 'text/csv;charset=utf-8');
}

document.addEventListener('click', e => {
  const t = e.target.closest('[data-go],[data-room],[data-query],[data-workshop],[data-detail],[data-set],[data-dia]'); if (!t) return;
  if (t.dataset.go) navigate(t.dataset.go);
  else if (t.dataset.room) { navigate('collection'); filters.house = t.dataset.room; filters.section = t.dataset.section; filters.exhibit = true; renderList(); }
  else if (t.dataset.query) { if ($('detail-dialog').open) $('detail-dialog').close(); navigate(t.dataset.target, t.dataset.query); if (t.dataset.completed) { filters.completed = true; renderList(); } }
  else if (t.dataset.workshop) { workshop = t.dataset.workshop; if (view === 'workshop') { page = 1; renderList(); } else navigate('workshop'); }
  else if (t.dataset.dia) { const o = $('salida-' + t.dataset.dia); o.open = true; o.scrollIntoView({block: 'start'}); o.firstElementChild.focus({preventScroll: true}); }
  else if (t.dataset.set) openSet(t.dataset.set);
  else if (t.dataset.detail) openDetail(t.dataset.detail, t.dataset.key);
});
$('nav').addEventListener('click', e => { const a = e.target.closest('[data-view]'); if (a) { e.preventDefault(); navigate(a.dataset.view); } });
$('menu').onclick = () => { const open = document.body.classList.toggle('nav-open'); $('menu').setAttribute('aria-expanded', String(open)); };
$('scrim').onclick = closeNav;
$('close-dialog').onclick = () => $('detail-dialog').close();
$('detail-dialog').addEventListener('click', e => { if (e.target === $('detail-dialog')) { const b = e.target.getBoundingClientRect(); if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom) e.target.close(); } });
window.addEventListener('hashchange', () => { const v = location.hash.slice(1) || 'overview'; if (D && Object.hasOwn(VIEWS, v) && v !== view) { view = v; filters = baseFilters(); page = 1; closeNav(); render(); } });

/* Los datos llegan con los nombres del juego; aquí se leen en español y el original queda en «en» para poder buscarlo. */
const SPOKEN = new Set(['name', 'title', 'family', 'parts', 'missing', 'correction', 'names', 'piece', 'mounted_names', 'map', 'detalle']);
function translate(data) {
  const names = new Map(Object.entries(data.nombres || {})), unnamed = data.sin_nombre || {};
  const say = s => names.get(s) ?? s.split(/( · | \/ |; |, | → |: | \()/).map(x => names.get(x) ?? x).join('');
  const walk = o => {
    const own = !Array.isArray(o) && unnamed[String(o.id || o.class || '').split('|')[0].split(' ').pop()], en = [];
    for (const [k, v] of Object.entries(o)) {
      if (k === 'historical_sources') continue; // títulos de documentos: se citan tal cual
      if (typeof v === 'string') {
        if (!SPOKEN.has(k)) continue;
        const s = own && (k === 'name' || / ?Parent$/.test(v)) ? own : say(v);
        if (s !== v) { o[k] = s; en.push(v); }
      } else if (Array.isArray(v) && typeof v[0] === 'string') { if (SPOKEN.has(k)) o[k] = v.map(say); }
      else if (v && typeof v === 'object') walk(v);
    }
    if (en.length) o.en = en.join(' ');
  };
  for (const k of ['inventory', 'catalogue', 'variants', 'photos', 'series', 'diario', 'expediciones', 'gran']) walk(data[k]);
  walk({doubts: data.meta.doubts || [], alerts: data.meta.alerts || []});
}

// Aplicación instalable: sw.js guarda lo último cargado para cuando no haya conexión.
let install = null;
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); install = e; if (D && view === 'updates') renderUpdates(); });
if ('serviceWorker' in navigator && location.protocol === 'https:' || location.hostname === 'localhost') navigator.serviceWorker?.register('sw.js').catch(() => {});

let loading = false;
async function loadData(manual = false) {
  if (loading) return; loading = true;
  try {
    const res = await fetch('data.json?t=' + Date.now(), {cache: 'no-store'});
    if (!res.ok) throw Error(res.status);
    const next = await res.json();
    if (!next.meta?.dataset_hash || !next.meta.revision ||
        !['inventory', 'catalogue', 'photos', 'diario', 'variants'].every(k => Array.isArray(next[k])) ||
        !Array.isArray(next.series?.sets) || !Array.isArray(next.expediciones?.stories) || !next.oficio) throw Error('Formato inválido');
    const refs = new Map(next.inventory.map(r => [r.ref, r]));
    if (refs.size !== next.inventory.length || refs.has(undefined) || next.meta.inventory_count !== refs.size) throw Error('Inventario incompleto');
    translate(next); const old = D; D = next; allByModel = null; byRef = refs;
    if (!old) { const v = location.hash.slice(1); view = Object.hasOwn(VIEWS, v) ? v : 'overview'; render(); }
    else if (old.meta.revision !== D.meta.revision || old.meta.dataset_hash !== D.meta.dataset_hash || JSON.stringify([old.gran,old.periodicos,old.logros,old.oficio,old.diario,old.series,old.expediciones,old.meta.doubts,old.meta.alerts]) !== JSON.stringify([D.gran,D.periodicos,D.logros,D.oficio,D.diario,D.series,D.expediciones,D.meta.doubts,D.meta.alerts])) { render(); toast('Nueva revisión cargada: ' + D.meta.revision); }
    else if (manual && !res.headers.get('x-sin-conexion')) toast('Ya tienes la última revisión publicada');
    if (res.headers.get('x-sin-conexion') && (manual || !old)) toast('Sin conexión: ves los datos de la última vez.');
  } catch (err) {
    if (!D) $('main').innerHTML = '<div class="empty"><h1>No se pudo abrir el archivo</h1><p>Vuelve a intentarlo con el botón Actualizar.</p></div>';
    else toast('No se pudo consultar la revisión. Tus datos actuales siguen disponibles.');
  } finally { loading = false; }
}
$('refresh').onclick = () => loadData(true);
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && D) loadData(false); });
setInterval(() => { if (document.visibilityState === 'visible' && D) loadData(false); }, 120000);
loadData();
