const assert = require('assert/strict');
const fs = require('fs');
const path = require('path');

process.env.DATABASE_URL = 'pglite://memory';
process.env.DB_SSL = 'false';
process.env.PORT = '0';

const database = require('../database/postgres');

async function request(baseUrl, method, route, body, adminId) {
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
  const schema = fs
    .readFileSync(path.join(__dirname, '..', 'database', 'schema.sql'), 'utf8')
    .replace(/^CREATE EXTENSION IF NOT EXISTS pgcrypto;\s*/im, '');
  await database.query(schema);

  const app = require('../server');
  const server = await new Promise((resolve) => {
    const instance = app.listen(0, '127.0.0.1', () => resolve(instance));
  });
  const address = server.address();
  const baseUrl = `http://127.0.0.1:${address.port}`;

  try {
    const ping = await request(baseUrl, 'GET', '/api/ping');
    assert.equal(ping.status, 200);

    const email = `admin.api.${Date.now()}@tiresis.test`;
    const registration = await request(baseUrl, 'POST', '/api/register-admin', {
      fullName: 'Administrador API', email, password: 'demo1234', companyName: 'TIRESIS Demo', plan: 'Premium'
    });
    assert.equal(registration.status, 201, JSON.stringify(registration.payload));
    const adminId = registration.payload.user.id;

    const login = await request(baseUrl, 'POST', '/api/login', { email, password: 'demo1234' });
    assert.equal(login.status, 200, JSON.stringify(login.payload));
    assert.equal(login.payload.admin.id, adminId);

    const guardCreate = await request(baseUrl, 'POST', '/api/guards', {
      full_name: 'Guardia API', document_id: 'API-001', email: 'guard.api@tiresis.test',
      telefono: '9991112233', direccion: 'Calle Demo', area: 'Acceso norte'
    }, adminId);
    assert.equal(guardCreate.status, 201, JSON.stringify(guardCreate.payload));
    const guardId = guardCreate.payload.guard.id;

    const guardUpdate = await request(baseUrl, 'PATCH', '/api/guards/API-001', {
      nombre: 'Guardia API Editado', area: 'Acceso principal', estado: 'En servicio'
    }, adminId);
    assert.equal(guardUpdate.status, 200, JSON.stringify(guardUpdate.payload));
    assert.equal(guardUpdate.payload.area, 'Acceso principal');

    const reportCreate = await request(baseUrl, 'POST', '/api/reports', {
      report_type_id: 8, status_id: 1, priority_id: 2,
      short_description: 'Area: Acceso principal | Reporte API', created_by_guard_id: guardId
    }, adminId);
    assert.equal(reportCreate.status, 201, JSON.stringify(reportCreate.payload));
    const reportId = reportCreate.payload.report.id;

    const reportUpdate = await request(baseUrl, 'PATCH', `/api/reports/${reportId}`, { status_id: 2 }, adminId);
    assert.equal(reportUpdate.status, 200, JSON.stringify(reportUpdate.payload));
    assert.equal(reportUpdate.payload.status_id, 2);

    const reports = await request(baseUrl, 'GET', '/api/reports', undefined, adminId);
    assert.equal(reports.status, 200);
    assert(reports.payload.some((report) => report.id === reportId));

    const entryCreate = await request(baseUrl, 'POST', '/api/entries-exits', {
      tipo: 'Entrada', descripcion: 'Nombre: Visitante API. Recepción', idRelacionado: 'API-001', categoria: 'resident'
    }, adminId);
    assert.equal(entryCreate.status, 201, JSON.stringify(entryCreate.payload));
    const entryId = entryCreate.payload.entry.id;
    const entryUpdate = await request(baseUrl, 'PATCH', `/api/entries-exits/${entryId}`, {
      tipo: 'Salida', descripcion: 'Salida de Visitante API'
    }, adminId);
    assert.equal(entryUpdate.status, 200, JSON.stringify(entryUpdate.payload));
    assert.equal(entryUpdate.payload.tipo, 'Salida');

    const buildingCreate = await request(baseUrl, 'POST', '/api/buildings', {
      id: 'building-api', name: 'Edificio API', geometry: [[20.97, -89.62], [20.98, -89.61], [20.96, -89.60]]
    }, adminId);
    assert.equal(buildingCreate.status, 201, JSON.stringify(buildingCreate.payload));

    const cameraCreate = await request(baseUrl, 'POST', '/api/cameras', {
      id: 'camera-api', name: 'Cámara API', area: 'Entrada', activa: true,
      primaryStreamUrl: 'https://example.test/demo.m3u8', primaryStreamType: 'hls'
    }, adminId);
    assert.equal(cameraCreate.status, 201, JSON.stringify(cameraCreate.payload));
    const cameraUpdate = await request(baseUrl, 'PATCH', '/api/cameras/camera-api', { name: 'Cámara API Editada' }, adminId);
    assert.equal(cameraUpdate.status, 200, JSON.stringify(cameraUpdate.payload));
    assert.equal(cameraUpdate.payload.name, 'Cámara API Editada');

    for (const [route, label] of [
      [`/api/reports/${reportId}`, 'reporte'],
      [`/api/entries-exits/${entryId}`, 'entrada/salida'],
      ['/api/buildings/building-api', 'edificio'],
      ['/api/cameras/camera-api', 'cámara'],
      ['/api/guards/API-001', 'guardia']
    ]) {
      const deletion = await request(baseUrl, 'DELETE', route, undefined, adminId);
      assert.equal(deletion.status, 200, `No se eliminó ${label}: ${JSON.stringify(deletion.payload)}`);
    }

    const guards = await request(baseUrl, 'GET', '/api/guards', undefined, adminId);
    assert.equal(guards.status, 200);
    assert(!guards.payload.some((guard) => guard.id === guardId));

    console.log('API CRUD validada: admin/login, guardias, reportes, entradas/salidas, edificios y cámaras.');
  } finally {
    await new Promise((resolve) => server.close(resolve));
    await database.pool.end();
  }
}

run().catch((error) => {
  console.error(error);
  process.exit(1);
});
