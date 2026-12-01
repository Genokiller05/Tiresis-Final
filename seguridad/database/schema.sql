CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$;

CREATE TABLE IF NOT EXISTS public.sites (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text NOT NULL UNIQUE,
  name text NOT NULL,
  address text,
  timezone text NOT NULL DEFAULT 'America/Mexico_City',
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO public.sites (id, code, name)
VALUES ('00000000-0000-0000-0000-000000000001', 'TIRESIS-DEMO', 'Sitio principal')
ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name;

CREATE TABLE IF NOT EXISTS public.admins (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  full_name text NOT NULL,
  email text NOT NULL UNIQUE,
  password text NOT NULL,
  company_name text,
  location text,
  lat double precision,
  lng double precision,
  zone jsonb,
  document_id text,
  role text NOT NULL DEFAULT 'admin',
  plan text NOT NULL DEFAULT 'Básico',
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.site_memberships (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES public.admins(id) ON DELETE CASCADE,
  role text NOT NULL DEFAULT 'admin',
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (site_id, user_id)
);

CREATE TABLE IF NOT EXISTS public.guards (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  "idEmpleado" text NOT NULL,
  document_id text,
  nombre text NOT NULL,
  full_name text,
  email text,
  password text,
  telefono text,
  phone text,
  direccion text,
  area text,
  foto text,
  photo_url text,
  role text NOT NULL DEFAULT 'guard',
  is_active boolean NOT NULL DEFAULT true,
  estado text NOT NULL DEFAULT 'Fuera de servicio',
  lat double precision,
  lng double precision,
  actividades jsonb NOT NULL DEFAULT '[]'::jsonb,
  "fechaContratacion" timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (site_id, "idEmpleado"),
  UNIQUE (site_id, document_id)
);

CREATE TABLE IF NOT EXISTS public.report_types (
  id integer PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE IF NOT EXISTS public.report_statuses (
  id integer PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE IF NOT EXISTS public.priorities (
  id integer PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

INSERT INTO public.report_types (id, code, name) VALUES
  (1, 'theft', 'Robo / Hurto'), (2, 'vandalism', 'Vandalismo'),
  (3, 'patrol', 'Rondín'), (4, 'fire', 'Incendio'),
  (5, 'technical', 'Falla técnica'), (6, 'suspicious', 'Actividad sospechosa'),
  (7, 'other', 'Otro'), (8, 'incident', 'Incidente'), (9, 'novelty', 'Novedad')
ON CONFLICT (id) DO UPDATE SET code = EXCLUDED.code, name = EXCLUDED.name;

INSERT INTO public.report_statuses (id, code, name) VALUES
  (1, 'pending', 'Pendiente'), (2, 'in_progress', 'En proceso'),
  (3, 'completed', 'Completado'), (31, 'cancelled', 'Cancelado'),
  (32, 'suspended', 'Suspendido')
ON CONFLICT (id) DO UPDATE SET code = EXCLUDED.code, name = EXCLUDED.name;

INSERT INTO public.priorities (id, code, name) VALUES
  (1, 'low', 'Baja'), (2, 'medium', 'Media'), (3, 'high', 'Alta'), (4, 'critical', 'Crítica')
ON CONFLICT (id) DO UPDATE SET code = EXCLUDED.code, name = EXCLUDED.name;

CREATE TABLE IF NOT EXISTS public.reports (
  id text PRIMARY KEY DEFAULT gen_random_uuid()::text,
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  shift_id text,
  report_type_id integer REFERENCES public.report_types(id),
  status_id integer REFERENCES public.report_statuses(id),
  priority_id integer REFERENCES public.priorities(id),
  location_id text,
  gps_lat double precision,
  gps_lng double precision,
  short_description text,
  created_by_guard_id uuid REFERENCES public.guards(id) ON DELETE SET NULL,
  evidence_urls jsonb NOT NULL DEFAULT '[]'::jsonb,
  detalles jsonb,
  "fechaHora" timestamptz,
  origen text,
  tipo text,
  "sitioArea" text,
  estado text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  closed_at timestamptz
);

CREATE TABLE IF NOT EXISTS public.evidences (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  storage_path text NOT NULL,
  mime_type text,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.report_evidences (
  report_id text NOT NULL REFERENCES public.reports(id) ON DELETE CASCADE,
  evidence_id uuid NOT NULL REFERENCES public.evidences(id) ON DELETE CASCADE,
  PRIMARY KEY (report_id, evidence_id)
);

CREATE TABLE IF NOT EXISTS public.entries_exits (
  id text PRIMARY KEY DEFAULT gen_random_uuid()::text,
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  "fechaHora" timestamptz NOT NULL DEFAULT now(),
  tipo text NOT NULL,
  descripcion text,
  "idRelacionado" text,
  categoria text,
  photo_url text,
  evidence_url text,
  image_url text,
  detalles jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.buildings (
  id text PRIMARY KEY,
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  name text NOT NULL,
  type text NOT NULL DEFAULT 'custom',
  geometry jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (site_id, name)
);

CREATE TABLE IF NOT EXISTS public.cameras (
  id text PRIMARY KEY,
  site_id uuid NOT NULL REFERENCES public.sites(id) ON DELETE CASCADE,
  name text NOT NULL,
  ip text,
  marca text,
  modelo text,
  area text,
  alertas integer NOT NULL DEFAULT 0,
  activa boolean NOT NULL DEFAULT true,
  primary_stream_url text,
  primary_stream_type text,
  stream_mode text NOT NULL DEFAULT 'single',
  stereo_enabled boolean NOT NULL DEFAULT false,
  left_stream_url text,
  left_stream_type text,
  right_stream_url text,
  right_stream_type text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.notifications (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id text NOT NULL,
  message text NOT NULL,
  type text NOT NULL DEFAULT 'assignment',
  status text NOT NULL DEFAULT 'pending',
  site_id uuid REFERENCES public.sites(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  acknowledged_at timestamptz,
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.weekly_reports (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  site_id uuid REFERENCES public.sites(id) ON DELETE CASCADE,
  start_date timestamptz NOT NULL,
  end_date timestamptz NOT NULL,
  summary_json jsonb NOT NULL,
  status text NOT NULL CHECK (status IN ('draft', 'published')),
  admin_notes text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_guards_site ON public.guards(site_id);
CREATE INDEX IF NOT EXISTS idx_reports_site_created ON public.reports(site_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_entries_site_created ON public.entries_exits(site_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_user_created ON public.notifications(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_weekly_reports_site_created ON public.weekly_reports(site_id, created_at DESC);

DROP TRIGGER IF EXISTS trg_admins_updated_at ON public.admins;
CREATE TRIGGER trg_admins_updated_at BEFORE UPDATE ON public.admins
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
DROP TRIGGER IF EXISTS trg_guards_updated_at ON public.guards;
CREATE TRIGGER trg_guards_updated_at BEFORE UPDATE ON public.guards
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
DROP TRIGGER IF EXISTS trg_reports_updated_at ON public.reports;
CREATE TRIGGER trg_reports_updated_at BEFORE UPDATE ON public.reports
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
DROP TRIGGER IF EXISTS trg_entries_updated_at ON public.entries_exits;
CREATE TRIGGER trg_entries_updated_at BEFORE UPDATE ON public.entries_exits
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
DROP TRIGGER IF EXISTS trg_buildings_updated_at ON public.buildings;
CREATE TRIGGER trg_buildings_updated_at BEFORE UPDATE ON public.buildings
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
DROP TRIGGER IF EXISTS trg_weekly_reports_updated_at ON public.weekly_reports;
CREATE TRIGGER trg_weekly_reports_updated_at BEFORE UPDATE ON public.weekly_reports
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
