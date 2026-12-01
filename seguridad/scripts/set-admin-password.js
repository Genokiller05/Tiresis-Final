const { Pool } = require('pg');

const connectionString = process.env.DATABASE_PUBLIC_URL || process.env.DATABASE_URL;
const email = String(process.env.ADMIN_EMAIL || '').trim().toLowerCase();
const password = String(process.env.ADMIN_PASSWORD || '').trim();

if (!connectionString || !email || !password) {
  throw new Error('Configure DATABASE_PUBLIC_URL/DATABASE_URL, ADMIN_EMAIL y ADMIN_PASSWORD.');
}

const isPrivate = /railway\.internal|localhost|127\.0\.0\.1/i.test(connectionString);
const pool = new Pool({
  connectionString,
  ssl: isPrivate ? false : { rejectUnauthorized: false }
});

async function run() {
  const result = await pool.query(
    'UPDATE public.admins SET password = $1, updated_at = now() WHERE lower(email) = $2 RETURNING id, email',
    [password, email]
  );
  if (result.rowCount !== 1) {
    throw new Error(`No se encontró exactamente un administrador con correo ${email}.`);
  }
  console.log(`Contraseña actualizada para ${result.rows[0].email}.`);
}

run()
  .catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
  })
  .finally(() => pool.end());
