const assert = require('assert/strict');
const fs = require('fs');
const path = require('path');
const { PGlite } = require('@electric-sql/pglite');

const DEFAULT_SITE_ID = '00000000-0000-0000-0000-000000000001';

async function validate() {
  const db = new PGlite();
  // PGlite incluye gen_random_uuid() en el núcleo, pero no distribuye el archivo
  // de control de pgcrypto. Railway PostgreSQL sí lo incluye.
  const schema = fs
    .readFileSync(path.join(__dirname, '..', 'database', 'schema.sql'), 'utf8')
    .replace(/^CREATE EXTENSION IF NOT EXISTS pgcrypto;\s*/im, '');

  await db.exec(schema);
  await db.exec(schema);

  const tables = await db.query(`
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
  `);
  const tableNames = new Set(tables.rows.map((row) => row.table_name));
  for (const required of ['admins', 'guards', 'reports', 'entries_exits', 'buildings', 'cameras', 'notifications', 'weekly_reports']) {
    assert(tableNames.has(required), `Falta la tabla ${required}`);
  }

  const admin = await db.query(
    `INSERT INTO public.admins (full_name, email, password, plan)
     VALUES ($1, $2, $3, 'Premium') RETURNING id`,
    ['Admin Demo', 'admin.crud@tiresis.test', 'demo1234']
  );
  const adminId = admin.rows[0].id;

  await db.query(
    `INSERT INTO public.site_memberships (site_id, user_id, role)
     VALUES ($1, $2, 'admin')`,
    [DEFAULT_SITE_ID, adminId]
  );

  const guard = await db.query(
    `INSERT INTO public.guards
      (site_id, "idEmpleado", document_id, nombre, full_name, email, telefono, area, estado)
     VALUES ($1, 'CRUD-001', 'CRUD-001', 'Guardia Demo', 'Guardia Demo',
             'guardia.crud@tiresis.test', '9991112233', 'Acceso norte', 'Fuera de servicio')
     RETURNING id`,
    [DEFAULT_SITE_ID]
  );
  const guardId = guard.rows[0].id;

  const updatedGuard = await db.query(
    `UPDATE public.guards SET area = 'Acceso principal', estado = 'En servicio'
     WHERE id = $1 RETURNING area, estado`,
    [guardId]
  );
  assert.equal(updatedGuard.rows[0].area, 'Acceso principal');
  assert.equal(updatedGuard.rows[0].estado, 'En servicio');

  const report = await db.query(
    `INSERT INTO public.reports
      (site_id, report_type_id, status_id, priority_id, short_description, created_by_guard_id)
     VALUES ($1, 8, 1, 2, 'Area: Acceso principal | Prueba CRUD', $2)
     RETURNING id, status_id`,
    [DEFAULT_SITE_ID, guardId]
  );
  const reportId = report.rows[0].id;
  assert.equal(report.rows[0].status_id, 1);

  const updatedReport = await db.query(
    'UPDATE public.reports SET status_id = 2 WHERE id = $1 RETURNING status_id',
    [reportId]
  );
  assert.equal(updatedReport.rows[0].status_id, 2);

  const entry = await db.query(
    `INSERT INTO public.entries_exits
      (site_id, tipo, descripcion, "idRelacionado", categoria)
     VALUES ($1, 'Entrada', 'Nombre: Visitante Demo. Recepción', 'CRUD-001', 'resident')
     RETURNING id`,
    [DEFAULT_SITE_ID]
  );
  const entryId = entry.rows[0].id;
  await db.query("UPDATE public.entries_exits SET tipo = 'Salida' WHERE id = $1", [entryId]);

  await db.query(
    `INSERT INTO public.buildings (id, site_id, name, geometry)
     VALUES ('building-crud', $1, 'Edificio CRUD', $2::jsonb)`,
    [DEFAULT_SITE_ID, JSON.stringify([[20.97, -89.62], [20.98, -89.61], [20.96, -89.60]])]
  );

  await db.query(
    `INSERT INTO public.cameras (id, site_id, name, activa, primary_stream_type)
     VALUES ('camera-crud', $1, 'Cámara CRUD', true, 'hls')`,
    [DEFAULT_SITE_ID]
  );
  await db.query("UPDATE public.cameras SET name = 'Cámara CRUD Editada' WHERE id = 'camera-crud'");

  await db.query('DELETE FROM public.reports WHERE id = $1', [reportId]);
  await db.query('DELETE FROM public.entries_exits WHERE id = $1', [entryId]);
  await db.query("DELETE FROM public.buildings WHERE id = 'building-crud'");
  await db.query("DELETE FROM public.cameras WHERE id = 'camera-crud'");
  await db.query('DELETE FROM public.guards WHERE id = $1', [guardId]);

  const remaining = await db.query(
    `SELECT
       (SELECT count(*)::int FROM public.guards WHERE id = $1) AS guards,
       (SELECT count(*)::int FROM public.reports WHERE id = $2) AS reports,
       (SELECT count(*)::int FROM public.entries_exits WHERE id = $3) AS entries`,
    [guardId, reportId, entryId]
  );
  assert.deepEqual(remaining.rows[0], { guards: 0, reports: 0, entries: 0 });

  await db.close();
  console.log(`Esquema idempotente validado; ${tableNames.size} tablas y CRUD principal correcto.`);
}

validate().catch((error) => {
  console.error(error);
  process.exit(1);
});
