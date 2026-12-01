const assert = require('assert/strict');

const baseUrl = (process.env.TEST_BASE_URL || '').replace(/\/$/, '');
const email = process.env.TEST_ADMIN_EMAIL;
const password = process.env.TEST_ADMIN_PASSWORD;

if (!baseUrl || !email || !password) {
  throw new Error('Configure TEST_BASE_URL, TEST_ADMIN_EMAIL y TEST_ADMIN_PASSWORD.');
}

async function request(method, route, body, adminId) {
  const response = await fetch(`${baseUrl}${route}`, {
    method,
    headers: {
      ...(body === undefined ? {} : { 'content-type': 'application/json' }),
      ...(adminId ? { 'x-admin-id': adminId } : {})
    },
    body: body === undefined ? undefined : JSON.stringify(body)
  });
  const text = await response.text();
  let payload = null;
  try { payload = text ? JSON.parse(text) : null; } catch (_) { payload = text; }
  return { status: response.status, payload };
}

async function run() {
  const suffix = Date.now().toString();
  const documentId = `RW-${suffix}`;
  const buildingId = `building-${suffix}`;
  const cameraId = `camera-${suffix}`;
  let adminId;
  let guardId;
  let reportId;
  let entryId;

  const ping = await request('GET', '/api/ping');
  assert.equal(ping.status, 200, JSON.stringify(ping.payload));

  let login = await request('POST', '/api/login', { email, password });
  if (login.status !== 200) {
    const registration = await request('POST', '/api/register-admin', {
      fullName: 'Administrador Demo TIRESIS',
      email,
      password,
      companyName: 'TIRESIS Demo',
      plan: 'Premium'
    });
    assert.equal(registration.status, 201, JSON.stringify(registration.payload));
    login = await request('POST', '/api/login', { email, password });
  }
  assert.equal(login.status, 200, JSON.stringify(login.payload));
  adminId = login.payload.admin.id;

  try {
    const guardCreate = await request('POST', '/api/guards', {
      full_name: 'Guardia Railway',
      document_id: documentId,
      email: `guard.${suffix}@tiresis.test`,
      telefono: '9991112233',
      direccion: 'Acceso de demostración',
      area: 'Acceso norte'
    }, adminId);
    assert.equal(guardCreate.status, 201, JSON.stringify(guardCreate.payload));
    guardId = guardCreate.payload.guard.id;

    const guardUpdate = await request('PATCH', `/api/guards/${documentId}`, {
      nombre: 'Guardia Railway Editado', area: 'Acceso principal', estado: 'En servicio'
    }, adminId);
    assert.equal(guardUpdate.status, 200, JSON.stringify(guardUpdate.payload));
    assert.equal(guardUpdate.payload.area, 'Acceso principal');

    const reportCreate = await request('POST', '/api/reports', {
      report_type_id: 8,
      status_id: 1,
      priority_id: 2,
      short_description: 'Area: Acceso principal | Prueba CRUD Railway',
      created_by_guard_id: guardId
    }, adminId);
    assert.equal(reportCreate.status, 201, JSON.stringify(reportCreate.payload));
    reportId = reportCreate.payload.report.id;

    const reportUpdate = await request('PATCH', `/api/reports/${reportId}`, { status_id: 2 }, adminId);
    assert.equal(reportUpdate.status, 200, JSON.stringify(reportUpdate.payload));
    assert.equal(reportUpdate.payload.status_id, 2);

    const entryCreate = await request('POST', '/api/entries-exits', {
      tipo: 'Entrada',
      descripcion: 'Nombre: Visitante Railway. Recepción',
      idRelacionado: documentId,
      categoria: 'resident'
    }, adminId);
    assert.equal(entryCreate.status, 201, JSON.stringify(entryCreate.payload));
    entryId = entryCreate.payload.entry.id;

    const entryUpdate = await request('PATCH', `/api/entries-exits/${entryId}`, {
      tipo: 'Salida', descripcion: 'Salida de Visitante Railway'
    }, adminId);
    assert.equal(entryUpdate.status, 200, JSON.stringify(entryUpdate.payload));
    assert.equal(entryUpdate.payload.tipo, 'Salida');

    const buildingCreate = await request('POST', '/api/buildings', {
      id: buildingId,
      name: 'Edificio Railway',
      geometry: [[20.97, -89.62], [20.98, -89.61], [20.96, -89.60]]
    }, adminId);
    assert.equal(buildingCreate.status, 201, JSON.stringify(buildingCreate.payload));

    const cameraCreate = await request('POST', '/api/cameras', {
      id: cameraId,
      name: 'Cámara Railway',
      area: 'Entrada',
      activa: true,
      primaryStreamUrl: 'https://example.test/demo.m3u8',
      primaryStreamType: 'hls'
    }, adminId);
    assert.equal(cameraCreate.status, 201, JSON.stringify(cameraCreate.payload));

    const cameraUpdate = await request('PATCH', `/api/cameras/${cameraId}`, {
      name: 'Cámara Railway Editada'
    }, adminId);
    assert.equal(cameraUpdate.status, 200, JSON.stringify(cameraUpdate.payload));
    assert.equal(cameraUpdate.payload.name, 'Cámara Railway Editada');

    const [guards, reports, entries, buildings, cameras] = await Promise.all([
      request('GET', '/api/guards', undefined, adminId),
      request('GET', '/api/reports', undefined, adminId),
      request('GET', '/api/entries-exits', undefined, adminId),
      request('GET', '/api/buildings', undefined, adminId),
      request('GET', '/api/cameras', undefined, adminId)
    ]);
    for (const result of [guards, reports, entries, buildings, cameras]) {
      assert.equal(result.status, 200, JSON.stringify(result.payload));
    }
    assert(guards.payload.some((guard) => guard.id === guardId));
    assert(reports.payload.some((report) => report.id === reportId));

    console.log(`CRUD remoto validado en ${baseUrl} con administrador ${email}.`);
  } finally {
    const cleanup = [
      reportId && `/api/reports/${reportId}`,
      entryId && `/api/entries-exits/${entryId}`,
      `/api/buildings/${buildingId}`,
      `/api/cameras/${cameraId}`,
      guardId && `/api/guards/${documentId}`
    ].filter(Boolean);
    for (const route of cleanup) {
      const deletion = await request('DELETE', route, undefined, adminId);
      if (![200, 404].includes(deletion.status)) {
        console.warn(`No se pudo limpiar ${route}:`, deletion.status, deletion.payload);
      }
    }
  }
}

run().catch((error) => {
  console.error(error);
  process.exit(1);
});
