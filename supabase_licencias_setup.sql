-- ─────────────────────────────────────────────────────────────────────────
-- Setup del servidor de licencias en Supabase.
-- Copia TODO este archivo y pégalo en: tu proyecto Supabase → SQL Editor →
-- "New query" → pega → Run. Se puede ejecutar una sola vez.
-- ─────────────────────────────────────────────────────────────────────────

create extension if not exists pgcrypto;

-- Catálogo de claves vendidas. max_devices = cuántos equipos puede activar
-- esa clave (configurable por clave, ej. 1 para licencia normal, 2-3 para
-- "licencia familiar").
create table if not exists public.licenses (
    key text primary key,
    max_devices int not null default 1,
    created_at timestamptz not null default now(),
    note text
);

-- Registro de en qué equipos se activó cada clave.
create table if not exists public.license_activations (
    id uuid primary key default gen_random_uuid(),
    license_key text not null references public.licenses(key),
    machine_fingerprint text not null,
    activated_at timestamptz not null default now(),
    unique (license_key, machine_fingerprint)
);

-- RLS activado SIN políticas para anon/authenticated: la tabla no es
-- accesible directamente desde la app. Todo pasa por la función de abajo.
alter table public.licenses enable row level security;
alter table public.license_activations enable row level security;

-- Única puerta de entrada que la app (con la clave "anon" pública) puede
-- usar. Corre con privilegios del dueño (security definer), por eso puede
-- leer/escribir las tablas aunque RLS las bloquee para todos los demás.
create or replace function public.activate_license(p_key text, p_fingerprint text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
    v_max_devices int;
    v_existing_count int;
    v_already_this_device boolean;
begin
    select max_devices into v_max_devices
    from public.licenses
    where key = p_key;

    if v_max_devices is null then
        return jsonb_build_object('ok', false, 'reason', 'not_found');
    end if;

    select exists(
        select 1 from public.license_activations
        where license_key = p_key and machine_fingerprint = p_fingerprint
    ) into v_already_this_device;

    if v_already_this_device then
        return jsonb_build_object('ok', true, 'reason', 'already_active_here');
    end if;

    select count(*) into v_existing_count
    from public.license_activations
    where license_key = p_key;

    if v_existing_count >= v_max_devices then
        return jsonb_build_object(
            'ok', false, 'reason', 'device_limit_reached',
            'max_devices', v_max_devices, 'activados', v_existing_count
        );
    end if;

    insert into public.license_activations (license_key, machine_fingerprint)
    values (p_key, p_fingerprint);

    return jsonb_build_object('ok', true, 'reason', 'activated');
end;
$$;

-- Solo esta función es invocable desde la app (rol "anon" = la clave
-- pública que va embebida en el .exe distribuido). Las tablas en sí
-- siguen bloqueadas por RLS para ese rol.
grant execute on function public.activate_license(text, text) to anon;
