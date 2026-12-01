const fs = require('fs');
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '..', '.env') });

if (!process.env.DATABASE_URL) {
  console.error('DATABASE_URL no está configurada.');
  process.exit(1);
}

const database = require('../database/postgres');

async function migrate() {
  const schemaPath = path.join(__dirname, '..', 'database', 'schema.sql');
  const schema = fs.readFileSync(schemaPath, 'utf8');
  await database.query(schema);
  const result = await database.query('SELECT current_database() AS database, now() AS migrated_at');
  console.log(`Esquema TIRESIS listo en ${result.rows[0].database} (${result.rows[0].migrated_at.toISOString()}).`);
  await database.pool.end();
}

migrate().catch(async (error) => {
  console.error('Error ejecutando la migración:', error.message);
  try { await database.pool.end(); } catch (_) { /* noop */ }
  process.exit(1);
});
