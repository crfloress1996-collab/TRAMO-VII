/**
 * PARTES DIARIOS – TRAMO VII
 * Servidor de la app «Parte diario» de los capataces (Google Apps Script).
 * Se pega UNA vez en Apps Script (desde la hoja «PARTES DIARIOS TRAMO VII»: Extensiones → Apps Script, o en un proyecto aparte),
 * y se implementa como «App web» (Ejecutar como: yo · Quién tiene acceso: cualquier persona).
 *
 * - POST {accion:'parte', ...}  guarda el parte (si el mismo ID ya existe, lo reemplaza: el capataz puede corregir y reenviar).
 * - GET  ?desde=AAAA-MM-DD&hasta=AAAA-MM-DD   devuelve los partes de esas fechas (para el residente / Claude).
 * - GET  sin parámetros   prueba: responde ok.
 */
const HOJA = 'PARTES';
const CAB = ['Recibido', 'ID', 'Versión', 'Fecha', 'Frente', 'Capataz', 'Avance del día', 'Total del día', 'Restricciones',
  'Fotos', 'Revisado (SÍ / NO)', 'Cargado al Excel', 'Observación del residente', 'Texto WhatsApp', 'Datos (JSON)'];
const ZONA = 'America/Lima';
const ID_HOJA = '1vlMXaHqo51Kw4w0sDlscQ_NgyVfQ3uoJrN3nkzULDgI';   // hoja PARTES DIARIOS TRAMO VII
function _ss() { return SpreadsheetApp.getActive() || SpreadsheetApp.openById(ID_HOJA); }

function _hoja() {
  const ss = _ss();
  let sh = ss.getSheetByName(HOJA);
  if (!sh) {
    sh = ss.getSheets().find(s => String(s.getRange(1, 2).getValue()) === 'ID') || ss.getSheets()[0];
    sh.setName(HOJA);
  }
  if (String(sh.getRange(1, 2).getValue()) !== 'ID') sh.getRange(1, 1, 1, CAB.length).setValues([CAB]);
  if (sh.getFrozenRows() < 1) {
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, CAB.length).setFontWeight('bold').setBackground('#1F3864').setFontColor('#ffffff');
    sh.setColumnWidth(14, 320); sh.setColumnWidth(15, 120);
  }
  return sh;
}
function _json(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

function _carpetaFotos() {
  const p = PropertiesService.getScriptProperties();
  let id = p.getProperty('CARPETA_FOTOS');
  if (id) { try { return DriveApp.getFolderById(id); } catch (e) {} }
  const ss = DriveApp.getFileById(_ss().getId());
  const padre = ss.getParents().hasNext() ? ss.getParents().next() : DriveApp.getRootFolder();
  const f = padre.createFolder('FOTOS PARTES DIARIOS');
  p.setProperty('CARPETA_FOTOS', f.getId());
  return f;
}
function _foto(b64, nombre) {
  const m = String(b64 || '').match(/^data:(.+?);base64,(.*)$/);
  if (!m) return '';
  const blob = Utilities.newBlob(Utilities.base64Decode(m[2]), m[1], nombre + '.jpg');
  const f = _carpetaFotos().createFile(blob);
  try { f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); } catch (e) {}   // la carpeta ya se comparte con link
  return 'https://drive.google.com/thumbnail?id=' + f.getId() + '&sz=w1200';
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (!p.desde && !p.id) return _json({ok: true, app: 'partes-tramo-vii', hora: Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd HH:mm')});
  const sh = _hoja();
  const n = sh.getLastRow() - 1;
  if (n <= 0) return _json({ok: true, partes: []});
  const v = sh.getRange(2, 1, n, CAB.length).getDisplayValues();
  const desde = p.desde || '0000', hasta = p.hasta || p.desde || '9999';
  const out = [];
  v.forEach((r, i) => {
    if (p.id && r[1] !== p.id) return;
    if (!p.id && (r[3] < desde || r[3] > hasta)) return;
    let d = {};
    try { d = JSON.parse(r[14] || '{}'); } catch (err) {}
    out.push({fila: i + 2, recibido: r[0], id: r[1], version: r[2], fecha: r[3], frente: r[4], capataz: r[5],
      avance: r[6], total: r[7], restricciones: r[8], fotos: r[9] ? r[9].split('\n') : [],
      revisado: r[10], cargado: r[11], obs_residente: r[12], texto: r[13], datos: d});
  });
  return _json({ok: true, partes: out});
}

function doPost(e) {
  const lock = LockService.getScriptLock(); lock.waitLock(25000);
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.accion !== 'parte') return _json({ok: false, error: 'Acción desconocida'});
    if (!/^P-[a-z]+-\d{4}-\d{2}-\d{2}-[a-z0-9]+$/i.test(d.id || '')) return _json({ok: false, error: 'Parte sin código'});
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d.fecha || '')) return _json({ok: false, error: 'Fecha no válida'});
    const sh = _hoja();
    const n = Math.max(0, sh.getLastRow() - 1);
    const ids = n ? sh.getRange(2, 2, n, 1).getValues().map(r => String(r[0])) : [];
    let fila = ids.indexOf(d.id) >= 0 ? ids.indexOf(d.id) + 2 : sh.getLastRow() + 1;
    const antes = fila <= sh.getLastRow() ? sh.getRange(fila, 1, 1, CAB.length).getValues()[0] : null;

    // fotos: las nuevas se suben; las ya subidas llegan como link
    const fotos = []; let errFoto = '';
    (d.fotos || []).slice(0, 8).forEach((f, i) => {
      if (/^https:\/\/drive\.google\.com\//.test(f)) fotos.push(f);
      else { try { const u = _foto(f, d.id + '_' + (i + 1)); if (u) fotos.push(u); } catch (ef) { errFoto = String(ef); } }
    });
    const datos = Object.assign({}, d); delete datos.fotos; delete datos.accion; delete datos.texto;
    const ahora = Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd HH:mm');
    const fila_v = [ahora, d.id, (antes ? (+antes[2] || 1) + 1 : 1), "'" + d.fecha, d.frente_nombre || d.frente,
      String(d.capataz || '').slice(0, 80), String(d.resumen || '').slice(0, 300), String(d.total || '').slice(0, 120),
      String(d.rx_txt || '').slice(0, 500), fotos.join('\n'),
      antes ? antes[10] : '', antes ? antes[11] : '', antes ? antes[12] : '',
      String(d.texto || '').slice(0, 20000), JSON.stringify(datos).slice(0, 45000)];
    if (antes && antes[11]) fila_v[11] = 'ACTUALIZADO DESPUÉS DE CARGAR (' + ahora + ')';
    sh.getRange(fila, 1, 1, CAB.length).setValues([fila_v]);
    return _json({ok: true, fila: fila, version: fila_v[2], fotos: fotos, error_fotos: errFoto || undefined});
  } catch (err) {
    return _json({ok: false, error: String(err)});
  } finally { lock.releaseLock(); }
}
