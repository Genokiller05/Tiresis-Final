# Panel administrativo TIRESIS

Aplicación Angular 21 con API Express y PostgreSQL, preparada para desplegarse en Railway.

## Configuración local

```powershell
npm ci
Copy-Item .env.example .env
```

Edite `.env` y configure una conexión PostgreSQL válida:

```dotenv
DATABASE_URL=postgresql://postgres:password@localhost:5432/tiresis
DB_SSL=false
PORT=3000
```

Para la referencia privada interna de Railway use `DB_SSL=false`. Para una conexión remota que exija TLS, omita esa variable.

## Base de datos

```powershell
npm run db:migrate
npm run test:database
```

La migración es idempotente y está en `database/schema.sql`.

## Desarrollo

Ejecute la API y Angular en terminales separadas:

```powershell
npm run start:server
npm start
```

El panel estará en `http://localhost:4200` y la API en `http://localhost:3000`.

## Producción

```powershell
npm run build
npm run start:prod
```

En producción, Express sirve los archivos compilados de Angular. El `Dockerfile` realiza estas operaciones automáticamente y usa el puerto entregado por Railway.

## Pruebas

```powershell
npm run test:database
npm run test:api
npm test -- --watch=false
npm run build
```

Las dos primeras pruebas emplean PostgreSQL embebido y no modifican la base configurada en `.env`.
