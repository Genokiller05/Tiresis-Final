# Sistema de Vigilancia TIRESIS

TIRESIS integra un panel administrativo Angular, una API Express y aplicaciones móviles para la operación de seguridad privada.

## Componentes

- `seguridad/`: panel web de administración y API Node.js/Express.
- `seguridad-movil/`: aplicación móvil React Native/Expo.
- `Tiresis/`: cliente Android nativo.

## Persistencia

La API usa PostgreSQL de forma directa mediante la variable `DATABASE_URL`. El esquema idempotente y sus datos de catálogo se encuentran en `seguridad/database/schema.sql`; ya no se requiere un proyecto Supabase para ejecutar el panel web.

## Panel web y API

```bash
cd seguridad
npm ci
copy .env.example .env
npm run db:migrate
npm run start:server
```

En otra terminal, para desarrollo:

```bash
cd seguridad
npm start
```

- API: `http://localhost:3000`
- Comprobación: `http://localhost:3000/api/ping`
- Panel Angular en desarrollo: `http://localhost:4200`

Para un arranque equivalente a producción, primero genere el panel y después inicie API y migraciones:

```bash
npm run build
npm run start:prod
```

La API sirve el panel compilado desde el mismo puerto.

## Despliegue en Railway

1. Cree un servicio PostgreSQL.
2. Despliegue la carpeta `seguridad` mediante su `Dockerfile`.
3. Asigne al servicio la referencia `DATABASE_URL` del PostgreSQL.
4. Configure `DB_SSL=false` cuando utilice la referencia privada interna de Railway.
5. Opcionalmente configure `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY` y `STRIPE_WEBHOOK_SECRET`.

El contenedor ejecuta automáticamente la migración antes de iniciar el servidor. Railway proporciona `PORT`; no es necesario fijarlo manualmente.

## Validación

```bash
npm run test:database
npm run test:api
npm test -- --watch=false
npm run build
```

`test:database` valida que el esquema pueda aplicarse más de una vez. `test:api` recorre altas, consultas, modificaciones y bajas de administradores, guardias, reportes, entradas/salidas, edificios y cámaras sobre PostgreSQL embebido de prueba.

## Alcance del demo

El acceso de administrador y las contraseñas se mantienen deliberadamente sencillos para este demo. Antes de producción deben incorporarse hash de contraseñas, sesiones firmadas, autorización por rol, gestión de secretos y almacenamiento persistente externo para archivos subidos.

## Entrega de cierre

- Aplicación desplegada: https://tiresis-web-production.up.railway.app
- Documento editable: [`Tiresis_cierre_proyecto.docx`](Tiresis_cierre_proyecto.docx)
- Documento final: [`Tiresis_cierre_proyecto.pdf`](Tiresis_cierre_proyecto.pdf)
- Evidencias: [`documentacion/evidencias/`](documentacion/evidencias/)
- Versión final: [`v1.0.0-demo`](https://github.com/Genokiller05/Tiresis-Final/tree/v1.0.0-demo)

La cuenta de demostración y las restricciones de seguridad se documentan dentro de la entrega formal.
