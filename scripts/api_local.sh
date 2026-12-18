#!/usr/bin/env bash
# API local en la Mac sobre un clúster desechable, para probar el Front con su proxy de Vite (T036 a T038).
#
# Uso.
#   bash scripts/api_local.sh [--sin-https] [--puerto 8000] [--quimica | --humo-022 | --humo-024 | --humo-025 | --humo-026]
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
# Con --humo-022 prepara el humo del R-18 oficial (spec 022, T356, humo_r18_oficial.feature). Salta la demostración 011 y la
# siembra de Química, y suma db/datos/humo_022_inventado.sql, con los cursos 999001 y 999002, sus tres secciones, el PI 5.1, las
# cinco cuentas del feature y el conjunto de reglas R-HUMO-022 de Ambiental, APROBADO con meta de 0,80. CONJUNTO_REGLAS apunta a
# él solo en este modo. Las cargas no se siembran, que las suben los profesores con los exports humo_022_*.xlsx de
# tests/datos_inventados/. Imprime la línea ABET_CLAVES_ARCHIVO=<ruta> del archivo de contraseñas, que el Front lee con la misma
# variable. Excluye a los otros cuatro modos, y el guion sale con 2 antes de armar nada.
#
# Con --humo-024 prepara el humo del .zip por SO (spec 024, T550). Como --humo-022, salta la demostración 011 y la siembra de Química, y
# corre scripts/sembrar_humo_024.py, que deja el curso 999001 de Ambiental con dos SO (4 y 5), sus secciones 901 a 903 con la carga
# publicada y el R-17 declarado, el análisis del curso declarado, el conjunto de reglas R-PRUEBA-022 aprobado y la cuenta
# coordinacion.curso@ con su fila de asignatura, para que el Front baje los dos .zip. Imprime también ABET_CLAVES_ARCHIVO=<ruta>.
# Excluye a los otros cuatro modos.
#
# Con --humo-025 prepara el humo y la medición de la spec 025 (T633, FR-298, SC-158 y SC-159). Hace lo de --humo-022 y suma después
# db/datos/humo_025_inventado.sql, con la 999001/902 dictada por coordinacion.curso@, los cursos 999003 y 999004 con su 901 y las
# cuentas de los cinco perfiles de la medición (profesor.901@, coordinacion.curso@, coordinacion.otra@, direccion.amb@ y
# direccion.doble@). El conjunto es R-HUMO-022 e imprime también ABET_CLAVES_ARCHIVO=<ruta>. Excluye a los otros cuatro modos.
#
# Con --humo-026 prepara el humo del tablero por rol (spec 026, T815; el Front lo recorre en e2e/humo_026.spec.ts, T820). Hace lo de
# la corrida sin opciones (la demostración 011 y Química General en 2026-1 con sus cargas de las secciones 701 a 703, más los datos de
# 2026-2 con las cargas de 450002/413, 5674/401 y 6511/401), que es la base del humo del tablero de hoy, y suma al final
# db/datos/humo_026_inventado.sql, sin cursos, secciones ni cargas nuevas. Las cuatro vistas de la ruta 28 son estas cuentas:
#   profesor           profesor.tablero026@example.invalid, que dicta la 701 y la 702 de 5643 en 2026-1, las dos con otro profesor
#   curso de varios    coordinador.quimica@example.invalid, que coordina 5643 con los profesores de la 701, la 702 y la 703
#   curso de uno       coordinacion.uno026@example.invalid, que coordina 6511 en 2026-2, con un solo profesor
#   carrera            coordinacion.carrera026@example.invalid, que coordina la carrera AMB
# Imprime también ABET_CLAVES_ARCHIVO=<ruta>, con las contraseñas de las cuentas del modo (sin imprimirlas). Excluye a los otros cuatro modos.
#
# Asigna contraseñas al azar a los profesores de prueba y a las coordinaciones de Ambiental y Química.
# scripts/asignar_clave.py las lee por la entrada estándar. Solo quedan en un archivo temporal con permisos 600
# fuera del repositorio, cuya ruta se imprime. SESION_SECRETO también se genera al azar y no se imprime.
#
# Con ABET_API_LOCAL_SECO=1 el guion solo imprime CONJUNTO, USUARIOS y SIEMBRAS y sale con 0 sin armar nada (lo usan
# tests/test_humo_022.py, tests/test_humo_024.py, tests/test_humo_025.py y tests/test_humo_026.py).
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
HUMO_022=0
HUMO_024=0
HUMO_025=0
HUMO_026=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --sin-https) SIN_HTTPS=1 ;;
        --puerto) PUERTO="${2:?Falta el número de puerto}"; shift ;;
        --quimica) QUIMICA=1 ;;
        --humo-022) HUMO_022=1 ;;
        --humo-024) HUMO_024=1 ;;
        --humo-025) HUMO_025=1 ;;
        --humo-026) HUMO_026=1 ;;
        *) echo "Opción desconocida $1. Uso: bash scripts/api_local.sh [--sin-https] [--puerto 8000] [--quimica] [--humo-022] [--humo-024] [--humo-025] [--humo-026]" >&2
           exit 2 ;;
    esac
    shift
done
if [ "$QUIMICA" -eq 1 ] && [ "$HUMO_022" -eq 1 ]; then
    echo "--humo-022 y --quimica se excluyen entre sí: cada una prepara su propia base. Elija una." >&2
    exit 2
fi

if [ "$HUMO_024" -eq 1 ] && { [ "$QUIMICA" -eq 1 ] || [ "$HUMO_022" -eq 1 ]; }; then
    echo "--humo-024, --humo-022 y --quimica se excluyen entre sí: cada una prepara su propia base. Elija una." >&2
    exit 2
fi

if [ "$HUMO_025" -eq 1 ] && { [ "$QUIMICA" -eq 1 ] || [ "$HUMO_022" -eq 1 ] || [ "$HUMO_024" -eq 1 ]; }; then
    echo "--humo-025, --humo-024, --humo-022 y --quimica se excluyen entre sí: cada una prepara su propia base. Elija una." >&2
    exit 2
fi

if [ "$HUMO_026" -eq 1 ] && { [ "$QUIMICA" -eq 1 ] || [ "$HUMO_022" -eq 1 ] || [ "$HUMO_024" -eq 1 ] || [ "$HUMO_025" -eq 1 ]; }; then
    echo "--humo-026, --humo-025, --humo-024, --humo-022 y --quimica se excluyen entre sí: cada una prepara su propia base. Elija una." >&2
    exit 2
fi

BD="abet_local"
ROL="abet_app"
USUARIOS=(docente410@example.invalid docente.varias@example.invalid coordinacion@example.invalid
          docente701@example.invalid docente702@example.invalid docente703@example.invalid coordinador.quimica@example.invalid)
CLAVES=""
CONJUNTO="R-2026-BORRADOR"
# Los archivos de db/datos/ que siembran --humo-022, --humo-025 y --humo-026, en el orden en que corren. El modo seco los imprime.
SIEMBRAS=()
if [ "$HUMO_022" -eq 1 ]; then
    # Los cinco de humo_022_inventado.sql y los tres de 2026-2 que no dependen de la siembra de Química.
    USUARIOS=(docente410@example.invalid docente.varias@example.invalid coordinacion@example.invalid
              profesor.901@example.invalid profesor.902@example.invalid profesor.999002@example.invalid
              coordinacion.curso@example.invalid direccion.amb@example.invalid)
    CONJUNTO="R-HUMO-022"
    SIEMBRAS=(humo_022_inventado.sql)
fi
if [ "$HUMO_024" -eq 1 ]; then
    # Las de mundo_022 de tests/cargas_de_prueba.py que escribe la siembra, más las tres de siempre en 2026-2.
    USUARIOS=(docente410@example.invalid docente.varias@example.invalid coordinacion@example.invalid
              profesor.901@example.invalid profesor.902@example.invalid profesor.903@example.invalid
              coordinacion.curso@example.invalid direccion.amb@example.invalid)
    CONJUNTO="R-PRUEBA-022"
fi
if [ "$HUMO_025" -eq 1 ]; then
    # Las de --humo-022 y las dos que suma humo_025_inventado.sql para los perfiles coord_curso y dir_doble.
    USUARIOS=(docente410@example.invalid docente.varias@example.invalid coordinacion@example.invalid
              profesor.901@example.invalid profesor.902@example.invalid profesor.999002@example.invalid
              coordinacion.curso@example.invalid direccion.amb@example.invalid
              coordinacion.otra@example.invalid direccion.doble@example.invalid)
    CONJUNTO="R-HUMO-022"
    SIEMBRAS=(humo_022_inventado.sql humo_025_inventado.sql)
fi
if [ "$HUMO_026" -eq 1 ]; then
    # Las siete de siempre y las tres que suma humo_026_inventado.sql. Esa siembra corre al final, después de la demostración 011, que
    # le da las cargas, así que no entra en el bucle de antes de la demostración.
    USUARIOS+=(profesor.tablero026@example.invalid coordinacion.uno026@example.invalid coordinacion.carrera026@example.invalid)
    SIEMBRAS=(humo_026_inventado.sql)
fi
if [ "${ABET_API_LOCAL_SECO:-0}" = "1" ]; then
    # Modo seco, para las pruebas. Imprime el conjunto de reglas, las cuentas que reciben clave y las siembras, y sale antes de
    # armar el clúster.
    echo "CONJUNTO=$CONJUNTO"
    echo "USUARIOS=${USUARIOS[*]}"
    echo "SIEMBRAS=${SIEMBRAS[*]:-}"
    exit 0
fi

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
VERSIONADAS=$(cd "$RAIZ/db/migration" && ls V*__*.sql | sort -t_ -k1,1V -k2,2n -k3,3n)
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
if [ "$HUMO_024" -eq 1 ]; then
    DATABASE_URL="host=$PGHOST port=$PGPORT dbname=$BD user=postgres" uv run --frozen python -I "$RAIZ/scripts/sembrar_humo_024.py"
elif [ "${#SIEMBRAS[@]}" -gt 0 ] && [ "$HUMO_026" -eq 0 ]; then
    for siembra in "${SIEMBRAS[@]}"; do
        psql_bd -f "$RAIZ/db/datos/$siembra" >/dev/null
        case "$siembra" in
            humo_022_inventado.sql)
                echo "ok datos del humo 022 (999001 con 901 y 902, 999002 con 901, PI 5.1, cinco cuentas y $CONJUNTO aprobado)" ;;
            humo_025_inventado.sql)
                echo "ok datos del humo 025 (999001/902 de coordinacion.curso, 999003 y 999004 con su 901 y los cinco perfiles)" ;;
        esac
    done
else
    psql_bd -f "$RAIZ/db/datos/quimica_2026_1_inventado.sql" >/dev/null
    DESCRIPCION_INSTRUMENTO="Portafolio inventado de Química General." \
        psql_bd -v aplicar=1 -v pi=6.1 -f "$RAIZ/db/datos/plan_quimica_2026_1.sql" >/dev/null
    echo "ok plan inventado de Química General (5643) en 2026-1"
fi

if [ "$QUIMICA" -eq 0 ] && [ "$HUMO_022" -eq 0 ] && [ "$HUMO_024" -eq 0 ] && [ "$HUMO_025" -eq 0 ]; then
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

if [ "$HUMO_026" -eq 1 ]; then
    for siembra in "${SIEMBRAS[@]}"; do
        psql_bd -f "$RAIZ/db/datos/$siembra" >/dev/null
    done
    echo "ok datos del humo 026 (profesor de la 701 y la 702 de 5643, coordinación de 6511 y de la carrera AMB)"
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
if [ "$HUMO_022" -eq 1 ] || [ "$HUMO_024" -eq 1 ] || [ "$HUMO_025" -eq 1 ] || [ "$HUMO_026" -eq 1 ]; then
    # El Front lee esta ruta como ABET_CLAVES_ARCHIVO, con una línea «correo clave» por cuenta.
    echo "ABET_CLAVES_ARCHIVO=$CLAVES"
fi
# Spec 018. generar_enlaces.py --local escribe en acceso.enlace_activacion, que solo el dueño ve. El socket es local y
# sin contraseña, así que la línea no trae ningún secreto; el humo de la activación del Front la usa.
echo "Dueño de la base, para generar_enlaces.py --local: DATABASE_URL=\"$DUENO\""

export DATABASE_URL="host=$PGHOST port=$PGPORT dbname=$BD user=$ROL"
SESION_SECRETO="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SESION_SECRETO
export PERIODO_VIGENTE=2026-2 CONJUNTO_REGLAS="$CONJUNTO" GUARDIA_DATOS_INVENTADOS=1
if [ "$SIN_HTTPS" -eq 1 ]; then
    export ABET_COOKIE_SIN_SECURE=1
    echo "Aviso: la cookie abet_sesion va sin Secure, solo en este servidor local."
fi

echo "API en http://127.0.0.1:$PUERTO/api (Ctrl+C la detiene y borra el clúster)"
cd "$RAIZ"
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port "$PUERTO" --no-access-log
