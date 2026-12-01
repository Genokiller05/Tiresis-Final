const { Pool } = require('pg');

const ALLOWED_TABLES = new Set([
  'admins',
  'buildings',
  'cameras',
  'entries_exits',
  'evidences',
  'guards',
  'notifications',
  'priorities',
  'report_evidences',
  'report_statuses',
  'report_types',
  'reports',
  'site_memberships',
  'sites',
  'weekly_reports'
]);

const JSON_COLUMNS = new Set([
  'admins.zone',
  'guards.actividades',
  'reports.evidence_urls',
  'reports.detalles',
  'entries_exits.detalles',
  'buildings.geometry',
  'weekly_reports.summary_json'
]);

const normalizeValue = (table, column, value) => {
  if (value !== null && typeof value === 'object' && JSON_COLUMNS.has(`${table}.${column}`)) {
    return JSON.stringify(value);
  }
  return value;
};

const quoteIdentifier = (identifier) => {
  if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(identifier)) {
    throw new Error(`Identificador SQL no permitido: ${identifier}`);
  }
  return `"${identifier.replace(/"/g, '""')}"`;
};

const databaseUrl = process.env.DATABASE_URL;
const isLocalConnection = !databaseUrl || /localhost|127\.0\.0\.1|railway\.internal/i.test(databaseUrl);
const ssl = process.env.DB_SSL === 'false' || isLocalConnection
  ? false
  : { rejectUnauthorized: false };

let pool;
if (databaseUrl?.startsWith('pglite://')) {
  // Motor PostgreSQL embebido sólo para pruebas locales; no se incluye en la imagen runtime.
  const { PGlite } = require('@electric-sql/pglite');
  const location = databaseUrl.slice('pglite://'.length) || 'memory://';
  const client = new PGlite(location === 'memory' ? 'memory://' : location);
  pool = {
    async query(text, params = []) {
      if (params.length === 0 && text.includes(';')) {
        await client.exec(text);
        return { rows: [], rowCount: 0 };
      }
      const result = await client.query(text, params);
      return {
        rows: result.rows || [],
        rowCount: result.affectedRows ?? result.rows?.length ?? 0
      };
    },
    end: () => client.close()
  };
} else {
  pool = new Pool({
    connectionString: databaseUrl,
    ssl,
    max: Number(process.env.DB_POOL_MAX || 10),
    idleTimeoutMillis: 30_000,
    connectionTimeoutMillis: 10_000
  });
}

const normalizeError = (error) => ({
  message: error.message,
  code: error.code,
  details: error.detail,
  hint: error.hint
});

class QueryBuilder {
  constructor(table) {
    if (!ALLOWED_TABLES.has(table)) {
      throw new Error(`Tabla no permitida: ${table}`);
    }

    this.table = table;
    this.action = 'select';
    this.payload = null;
    this.filters = [];
    this.orderBy = null;
    this.rowLimit = null;
    this.selection = '*';
    this.selectOptions = {};
    this.returning = false;
    this.singleMode = null;
    this.conflictColumns = [];
  }

  select(columns = '*', options = {}) {
    this.selection = columns || '*';
    this.selectOptions = options || {};
    if (this.action !== 'select') this.returning = true;
    return this;
  }

  insert(rows) {
    this.action = 'insert';
    this.payload = Array.isArray(rows) ? rows : [rows];
    return this;
  }

  update(values) {
    this.action = 'update';
    this.payload = values || {};
    return this;
  }

  delete() {
    this.action = 'delete';
    return this;
  }

  upsert(rows, options = {}) {
    this.action = 'upsert';
    this.payload = Array.isArray(rows) ? rows : [rows];
    this.conflictColumns = String(options.onConflict || 'id')
      .split(',')
      .map((column) => column.trim())
      .filter(Boolean);
    return this;
  }

  eq(column, value) {
    this.filters.push({ operator: '=', column, value });
    return this;
  }

  ilike(column, value) {
    this.filters.push({ operator: 'ILIKE', column, value });
    return this;
  }

  in(column, values) {
    this.filters.push({ operator: 'IN', column, value: Array.isArray(values) ? values : [] });
    return this;
  }

  gte(column, value) {
    this.filters.push({ operator: '>=', column, value });
    return this;
  }

  lte(column, value) {
    this.filters.push({ operator: '<=', column, value });
    return this;
  }

  match(values = {}) {
    Object.entries(values).forEach(([column, value]) => this.eq(column, value));
    return this;
  }

  order(column, options = {}) {
    this.orderBy = { column, ascending: options.ascending !== false };
    return this;
  }

  limit(value) {
    this.rowLimit = Number(value);
    return this;
  }

  single() {
    this.singleMode = 'single';
    this.rowLimit = 2;
    return this;
  }

  maybeSingle() {
    this.singleMode = 'maybeSingle';
    this.rowLimit = 2;
    return this;
  }

  then(resolve, reject) {
    return this.execute().then(resolve, reject);
  }

  buildWhere(values) {
    if (this.filters.length === 0) return '';

    const fragments = this.filters.map((filter) => {
      const column = `t.${quoteIdentifier(filter.column)}`;
      if (filter.operator === 'IN') {
        if (filter.value.length === 0) return 'FALSE';
        const placeholders = filter.value.map((item) => {
          values.push(item);
          return `$${values.length}`;
        });
        return `${column} IN (${placeholders.join(', ')})`;
      }

      values.push(filter.value);
      return `${column} ${filter.operator} $${values.length}`;
    });

    return ` WHERE ${fragments.join(' AND ')}`;
  }

  buildSelection() {
    if (this.selection === '*') return { columns: 't.*', join: '' };

    const hasSiteRelation = this.table === 'site_memberships' && /sites\s*\(/i.test(this.selection);
    const withoutRelations = this.selection.replace(/sites\s*\([^)]*\)/gi, '');
    const plainColumns = withoutRelations
      .split(',')
      .map((column) => column.trim())
      .filter(Boolean)
      .map((column) => `t.${quoteIdentifier(column)}`);

    if (hasSiteRelation) {
      plainColumns.push("json_build_object('id', s.id, 'name', s.name) AS sites");
    }

    return {
      columns: plainColumns.length > 0 ? plainColumns.join(', ') : 't.*',
      join: hasSiteRelation ? ' LEFT JOIN public.sites s ON s.id = t.site_id' : ''
    };
  }

  buildReturning() {
    if (!this.returning) return '';
    if (this.selection === '*') return ' RETURNING *';
    const columns = this.selection
      .split(',')
      .map((column) => column.trim())
      .filter((column) => /^[A-Za-z_][A-Za-z0-9_]*$/.test(column))
      .map(quoteIdentifier);
    return columns.length > 0 ? ` RETURNING ${columns.join(', ')}` : ' RETURNING *';
  }

  async execute() {
    try {
      const table = `public.${quoteIdentifier(this.table)}`;
      const values = [];
      let sql;

      if (this.action === 'select') {
        const selection = this.buildSelection();
        if (this.selectOptions.count === 'exact' && this.selectOptions.head) {
          sql = `SELECT COUNT(*)::int AS count FROM ${table} t`;
        } else {
          sql = `SELECT ${selection.columns} FROM ${table} t${selection.join}`;
        }
        sql += this.buildWhere(values);
        if (this.orderBy && !(this.selectOptions.count === 'exact' && this.selectOptions.head)) {
          sql += ` ORDER BY t.${quoteIdentifier(this.orderBy.column)} ${this.orderBy.ascending ? 'ASC' : 'DESC'}`;
        }
        if (Number.isFinite(this.rowLimit) && this.rowLimit > 0) sql += ` LIMIT ${this.rowLimit}`;
      } else if (this.action === 'insert' || this.action === 'upsert') {
        const rows = this.payload || [];
        if (rows.length === 0) return { data: [], error: null, count: 0 };
        const columns = [...new Set(rows.flatMap((row) => Object.keys(row)))];
        const rowSql = rows.map((row) => {
          const placeholders = columns.map((column) => {
            const value = row[column] === undefined ? null : row[column];
            values.push(normalizeValue(this.table, column, value));
            return `$${values.length}`;
          });
          return `(${placeholders.join(', ')})`;
        });
        sql = `INSERT INTO ${table} (${columns.map(quoteIdentifier).join(', ')}) VALUES ${rowSql.join(', ')}`;

        if (this.action === 'upsert') {
          const conflicts = this.conflictColumns.length > 0 ? this.conflictColumns : ['id'];
          const updateColumns = columns.filter((column) => !conflicts.includes(column));
          sql += ` ON CONFLICT (${conflicts.map(quoteIdentifier).join(', ')}) `;
          sql += updateColumns.length > 0
            ? `DO UPDATE SET ${updateColumns.map((column) => `${quoteIdentifier(column)} = EXCLUDED.${quoteIdentifier(column)}`).join(', ')}`
            : 'DO NOTHING';
        }
        sql += this.buildReturning();
      } else if (this.action === 'update') {
        const entries = Object.entries(this.payload || {}).filter(([, value]) => value !== undefined);
        if (entries.length === 0) return { data: [], error: null, count: 0 };
        const assignments = entries.map(([column, value]) => {
          values.push(normalizeValue(this.table, column, value));
          return `${quoteIdentifier(column)} = $${values.length}`;
        });
        sql = `UPDATE ${table} AS t SET ${assignments.join(', ')}`;
        sql += this.buildWhere(values);
        sql += this.buildReturning();
      } else if (this.action === 'delete') {
        sql = `DELETE FROM ${table} AS t`;
        sql += this.buildWhere(values);
        sql += this.buildReturning();
      }

      const result = await pool.query(sql, values);
      if (this.selectOptions.count === 'exact' && this.selectOptions.head) {
        return { data: null, error: null, count: Number(result.rows[0]?.count || 0) };
      }

      let data = result.rows;
      if (this.singleMode) {
        if (result.rows.length === 1) data = result.rows[0];
        else if (this.singleMode === 'maybeSingle' && result.rows.length === 0) data = null;
        else {
          return {
            data: null,
            error: { message: 'Se esperaba una sola fila.', code: 'PGRST116' },
            count: result.rowCount
          };
        }
      }

      return { data, error: null, count: result.rowCount };
    } catch (error) {
      return { data: null, error: normalizeError(error), count: null };
    }
  }
}

const storage = {
  from() {
    return {
      async upload() {
        return { data: null, error: { message: 'El almacenamiento remoto no está configurado.' } };
      },
      getPublicUrl(storagePath) {
        const normalized = String(storagePath || '').replace(/^\/+/, '');
        return { data: { publicUrl: normalized.startsWith('http') ? normalized : `/uploads/${normalized}` } };
      }
    };
  }
};

module.exports = {
  from: (table) => new QueryBuilder(table),
  pool,
  query: (text, params) => pool.query(text, params),
  storage
};
