#!/usr/bin/env bash
# API local en la Mac sobre un clúster desechable, para probar el Front con su proxy de Vite (T036 a T038).
#
# Uso.
#   bash scripts/api_local.sh [--sin-https] [--puerto 8000] [--quimica]
#
# El guion arma con db/pruebas/cluster_desechable.sh un clúster de PostgreSQL 18 desechable, con su socket
# propio y sin TCP, así que nunca toca el clúster de la Mac (localhost:5432) ni abet_sis_med_dev. En ese
# clúster crea la base abet_local con V1_01 a la última migración versionada y las R__, en el orden de
# db/pruebas/correr_pruebas.sh, y corre después la guardia de datos inventados, el rol de la aplicación
# abet_app de db/plataforma/neon/crear_rol_app.sql, sin contraseña, y las semillas de 2026-2.
#
# Prepara Química General (5643) en 2026-1 con su plan de medición y una descripción inventada. Para P9 y P10
# corre primero la siembra de la demostración (spec 011) y luego el ensayo de 5643 en 2026-1.
# Con --quimica prepara el humo de P7 (spec 012), que sube sus propios exports de 5643 en 2026-1.
#
# Asigna contraseñas al azar a los profesores de prueba y a las coordinaciones de Ambiental y Química.
# scripts/asignar_clave.py las lee por la entrada estándar. Solo quedan en un archivo temporal con permisos 600
# fuera del repositorio, cuya ruta se imprime. SESION_SECRETO también se genera al azar y no se imprime.
#
# Después arranca uvicorn en 127.0.0.1 con la conexión del rol de la aplicación. --sin-https deja la cookie
# abet_sesion sin el atributo Secure, porque el navegador no devuelve una cookie Secure por http, y la API
# solo lo admite con una base local y fuera de Vercel (app/configuracion.py). Al cortarlo con Ctrl+C, el
# guion apaga y borra el clúster y el archivo de contraseñas.

set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PUERTO=8000
SIN_HTTPS=0
QUIMICA=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --sin-https) SIN_HTTPS=1 ;;
        --puerto) PUERTO="${2:?Falta el número de puerto}"; shift ;;
        --quimica) QUIMICA=1 ;;
        *) echo "Opción desconocida $1. Uso: bash scripts/api_local.sh [--sin-https] [--puerto 8000] [--quimica]" >&2; exit 2 ;;
    esac
    shift
done

BD="abet_local"
ROL="abet_app"
USUARIOS=(docente410@example.invalid docente.varias@example.invalid coordinacion@example.invalid
          docente701@example.invalid docente702@example.invalid docente703@example.invalid coordinador.quimica@example.invalid)
CLAVES=""

unset PGHOSTADDR PGSERVICE PGPASSWORD PGPASSWORD_LECTURA
source "$RAIZ/db/pruebas/cluster_desechable.sh"
iniciar_cluster_desechable
if [ -z "${ABET_CLUSTER_DESECHABLE:-}" ]; then
    echo "La API local corre solo en un clúster desechable de la Mac; nada se crea." >&2
    exit 2
fi

terminar() {
    [ -n "$CLAVES" ] && rm -f "$CLAVES"
    detener_cluster_desechable
    echo "Clúster desechable apagado y borrado."
}
trap terminar EXIT
trap 'exit 130' INT TERM

export PGCLIENTENCODING=UTF8
psql_bd() { psql -X -q -v ON_ERROR_STOP=1 -d "$BD" "$@"; }

psql -X -q -v ON_ERROR_STOP=1 -d postgres -c "CREATE DATABASE $BD TEMPLATE template0 ENCODING 'UTF8'"
psql_bd -c "CREATE SCHEMA abet" -c "CREATE SCHEMA acceso"
VERSIONADAS=$(cd "$RAIZ/db/migration" && ls V*__*.sql | sort -t_ -k1,1V -k2,2n)
REPETIBLES=$(cd "$RAIZ/db/migration" && ls R__*.sql | LC_ALL=C sort)
for migracion in $VERSIONADAS $REPETIBLES; do
    PGOPTIONS="-c client_min_messages=warning" psql_bd -1 -f "$RAIZ/db/migration/$migracion" >/dev/null
done
echo "ok migraciones"
psql_bd -f "$RAIZ/db/plataforma/neon/guardia_datos_inventados.sql" >/dev/null
env -u APP_DB_CLAVE psql -X -q -v ON_ERROR_STOP=1 -v rol_app="$ROL" -d "$BD" \
    -f "$RAIZ/db/plataforma/neon/crear_rol_app.sql" >/dev/null
for datos in periodo_2026_2_inventado.sql varias_secciones_2026_2_inventado.sql; do
    psql_bd -f "$RAIZ/db/datos/$datos" >/dev/null
done
echo "ok guardia, rol $ROL sin contraseña y datos inventados de 2026-2"
psql_bd -f "$RAIZ/db/datos/quimica_2026_1_inventado.sql" >/dev/null
DESCRIPCION_INSTRUMENTO="Portafolio inventado de Química General." \
    psql_bd -v aplicar=1 -v pi=6.1 -f "$RAIZ/db/datos/plan_quimica_2026_1.sql" >/dev/null
echo "ok plan inventado de Química General (5643) en 2026-1"

if [ "$QUIMICA" -eq 0 ]; then
    # Los archivos del ensayo y su respaldo se borran junto con el clúster.
    DEMOSTRACION="$(mktemp -d "$PGHOST/abet_demo_011_XXXXXX")"
    MAESTRAS="$RAIZ/tests/datos_inventados/maestras_011"
    cp "$MAESTRAS/2026-1_5643.csv" "$DEMOSTRACION/maestra.csv"
    export PGDATABASE="$BD" CONJUNTO_REGLAS=R-2026-BORRADOR
    (
        cd "$RAIZ"
        uv run --frozen python -I db/herramientas/sembrar_demostracion.py --rama demo --aplicar \
            --base-del-ensayo "$PGHOST/$BD" --respaldo-en "$DEMOSTRACION/respaldo" --rol-lectura postgres
        uv run --frozen python -I scripts/generar_exports_desde_maestra.py --maestra "$DEMOSTRACION/maestra.csv" \
            --programacion "$MAESTRAS/programacion.csv" --salida "$DEMOSTRACION/exports" \
            --periodo 2026-1 --asignatura 5643 --pi 6.1 --fecha 2026-07-15-00-00-00
        uv run --frozen python -I db/herramientas/ensayar_capacitacion.py --maestra "$DEMOSTRACION/maestra.csv" \
            --exports "$DEMOSTRACION/exports" --r17 "$DEMOSTRACION/r17" \
            --base-del-ensayo "$PGHOST/$BD" --rol-lectura postgres
    )
fi

# El archivo de contraseñas vive en la carpeta temporal del sistema, fuera del repositorio, con permisos 600.
TEMPORAL="${TMPDIR:-/tmp}"
CLAVES="$(umask 077 && mktemp "${TEMPORAL%/}/abet_api_local_claves_XXXXXX")"
DUENO="host=$PGHOST port=$PGPORT dbname=$BD user=postgres"
for correo in "${USUARIOS[@]}"; do
    clave="$(python3 -c 'import secrets; print(secrets.token_urlsafe(18))')"
    printf '%s\n' "$clave" | (cd "$RAIZ" && DATABASE_URL="$DUENO" uv run --frozen python scripts/asignar_clave.py \
        --correo "$correo") >/dev/null
    printf '%s %s\n' "$correo" "$clave" >>"$CLAVES"
done
unset clave
echo "ok contraseñas de ${USUARIOS[*]} en $CLAVES (permisos 600; se borra al cortar el guion)"
# Spec 018. generar_enlaces.py --local escribe en acceso.enlace_activacion, que solo el dueño ve. El socket es local y
# sin contraseña, así que la línea no trae ningún secreto; el humo de la activación del Front la usa.
echo "Dueño de la base, para generar_enlaces.py --local: DATABASE_URL=\"$DUENO\""

export DATABASE_URL="host=$PGHOST port=$PGPORT dbname=$BD user=$ROL"
SESION_SECRETO="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SESION_SECRETO
export PERIODO_VIGENTE=2026-2 CONJUNTO_REGLAS=R-2026-BORRADOR GUARDIA_DATOS_INVENTADOS=1
if [ "$SIN_HTTPS" -eq 1 ]; then
    export ABET_COOKIE_SIN_SECURE=1
    echo "Aviso: la cookie abet_sesion va sin Secure, solo en este servidor local."
fi

echo "API en http://127.0.0.1:$PUERTO/api (Ctrl+C la detiene y borra el clúster)"
cd "$RAIZ"
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port "$PUERTO" --no-access-log
