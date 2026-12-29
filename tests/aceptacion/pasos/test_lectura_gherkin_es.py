"""T010. pytest-bdd 9 lee en español los escenarios de los .feature de specs/, sin copiarlos ni moverlos.

Resultado de la prueba de tasks.md. pytest-bdd 9.0.0, con el analizador oficial de Gherkin
(gherkin-official 42), reconoce `# language: es` con Característica, Antecedentes, Escenario,
Esquema del escenario, Ejemplos y los pasos Dado, Cuando, Entonces, Y y Pero, así que behave con
lang = es no hace falta.

Los pasos ejecutables llegan con T050. Hasta entonces, scenarios() arma sus funciones de prueba
dentro de clases que pytest no recoge (su nombre no empieza con Test). Así se comprueba que la ruta
relativa y la lectura funcionan sin dejar la suite en rojo por pasos sin definir y sin escenarios
que pasan con pasos vacíos. Los conteos de referencia salen del texto del archivo con expresiones
regulares, sin el analizador de Gherkin, de modo que un cambio válido del .feature (otro título,
otro paso en Antecedentes u otra tabla de Ejemplos) mueve el texto y lo leído por igual. Los
nombres exactos de los pasos quedan para T050.

La prueba lee lo que arma el analizador con tres objetos de pytest-bdd que no están en su
`__all__` (get_features, Feature y scenario_wrapper_template_registry). Por eso pyproject.toml
admite solo parches de pytest-bdd (~=9.0.0), y una versión nueva entra solo si esta prueba pasa con
ella.
"""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import scenarios
from pytest_bdd.feature import get_features
from pytest_bdd.parser import Feature
from pytest_bdd.scenario import scenario_wrapper_template_registry

RAIZ = Path(__file__).resolve().parents[3]
CARGA = "specs/001-mvp-carga-r17/aceptacion/carga.feature"
R17 = "specs/001-mvp-carga-r17/aceptacion/r17_constancia.feature"
EXPORTS = "specs/003-exports-blackboard/aceptacion/exports_blackboard.feature"
RESULTADOS = "specs/004-reportes-docente/aceptacion/resultados.feature"
ALCANCE = "specs/004-reportes-docente/aceptacion/alcance_y_privacidad.feature"
# Los cuatro archivos de la spec 005, con las historias que spec.md asigna a cada uno (T012 de su tasks.md).
HISTORIAS_DE_LA_SPEC_005 = {"semaforo": (45, 46), "declaracion": (47, 48, 49, 53, 54), "r17_desde_la_base": (50, 51),
                            "navegacion": (52,)}
SPEC_005 = tuple(f"specs/005-oportunidades-de-mejora/aceptacion/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_005)
PROGRAMACION = "specs/006-programacion-docente/aceptacion/programacion_docente.feature"
SIN_DOCENTE = "specs/006-programacion-docente/aceptacion/secciones_sin_docente.feature"
SIGUIENTE_PASO = "specs/007-experiencia-por-cuenta/aceptacion/siguiente_paso.feature"
ANTES_DE_SUBIR = "specs/007-experiencia-por-cuenta/aceptacion/antes_de_subir.feature"
QUE_CORREGIR = "specs/007-experiencia-por-cuenta/aceptacion/que_corregir.feature"
ROTULOS = "specs/007-experiencia-por-cuenta/aceptacion/rotulos_por_cuenta.feature"
AVANCE = "specs/007-experiencia-por-cuenta/aceptacion/avance_del_registro.feature"
SPEC_007 = (SIGUIENTE_PASO, ANTES_DE_SUBIR, QUE_CORREGIR, ROTULOS, AVANCE)
# Los doce archivos de la spec 008, con las historias que spec.md asigna a cada uno (T013 de su tasks.md).
HISTORIAS_DE_LA_SPEC_008 = {
    "catalogo_industrial": (67, 68, 69), "alcance_coordinacion": (70, 71, 72), "periodo_elegido": (73,),
    "exports_capacitacion": (74,), "carga_quimica": (75, 76, 77), "r17_industrial": (78,),
    "avance_del_curso": (79, 80), "sistema_visual": (81, 82), "ensayo_y_conciliacion": (83, 84),
    "capacitacion_en_develop": (85, 86, 89), "guia_y_privacidad": (87, 88), "matriz_cumplimiento": (90,),
}
SPEC_008_DIR = "specs/008-ciclo-quimica-industrial/aceptacion"
SPEC_008 = tuple(f"{SPEC_008_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_008)
# Los tres archivos de la spec 009, con las historias que spec.md asigna a cada uno (T014 de su tasks.md).
HISTORIAS_DE_LA_SPEC_009 = {
    "resumen_del_curso": (91, 93), "pantalla_resumen_del_curso": (92,), "conciliacion_del_curso": (94,),
}
SPEC_009_DIR = "specs/009-resumen-del-curso/aceptacion"
SPEC_009 = tuple(f"{SPEC_009_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_009)
# Los cuatro archivos de la spec 010, con las historias que spec.md asigna a cada uno (T014 de su tasks.md).
HISTORIAS_DE_LA_SPEC_010 = {"nombre_en_la_base": (95,), "programacion_con_nombre": (96,),
                            "profesores_en_el_r17": (97, 98), "privacidad_del_nombre": (99,)}
SPEC_010_DIR = "specs/010-nombre-del-profesor/aceptacion"
SPEC_010 = tuple(f"{SPEC_010_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_010)
# Los tres archivos de la spec 014, con las historias que spec.md asigna a cada uno (T010 de su tasks.md).
# Enmienda del 2026-12-10 (US-288). tarjeta_de_ingreso.feature trae P1 como el ingreso de IQBF.
HISTORIAS_DE_LA_SPEC_014 = {"identidad_visual": (119, 121, 122), "encabezado_ulima": (120,), "pantallas_ulima": (123,),
                            "tarjeta_de_ingreso": (288,)}
SPEC_014_DIR = "specs/014-identidad-visual-ulima/aceptacion"
SPEC_014 = tuple(f"{SPEC_014_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_014)
# Los cuatro archivos de la spec 015, con las historias que spec.md asigna a cada uno (T010 de su tasks.md).
# Cambio del 2026-12-10 (spec 021). US-128 se retira con sus escenarios y respuesta_de_la_meta.feature queda solo con US-125.
HISTORIAS_DE_LA_SPEC_015 = {"alumnos_para_la_meta": (124,), "respuesta_de_la_meta": (125,),
                            "alumnos_que_no_cuentan": (126,), "meta_en_mis_logros": (127,)}
SPEC_015_DIR = "specs/015-alumnos-para-la-meta/aceptacion"
SPEC_015 = tuple(f"{SPEC_015_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_015)
# Los cinco archivos de la spec 016 con escenarios, con las historias que spec.md asigna a cada uno (T010 de su tasks.md). Cambio del
# 2026-12-10 (spec 022, T314). r18_hojas.feature (US-130, US-131 y US-142) y r18_en_p8.feature (US-132) quedan sin escenarios, porque la
# spec 022 los retiró todos con su comentario, y salen de este registro. Los siete archivos siguen en disco con su historia.
HISTORIAS_DE_LA_SPEC_016 = {"r18_descarga": (129,),
                            "coordinacion_que_dicta": (133, 134, 136), "subir_desde_p2": (135,),
                            "puesta_en_marcha_ambiental": (137, 138, 139, 140),
                            "humo_con_la_cuenta_del_director": (141,)}
SPEC_016_DIR = "specs/016-r18-y-doble-rol/aceptacion"
SPEC_016 = tuple(f"{SPEC_016_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_016)
# Los siete archivos de la spec 017 con escenarios, con las historias que spec.md asigna a cada uno (T010 de su tasks.md). Cambio del
# 2026-12-10 (spec 022, T314). r18_acciones_con_categorias.feature (US-151), r18_sintesis_bloque.feature (US-152) y
# r18_sintesis_conteos.feature (US-153 y US-154) quedan sin escenarios, porque la spec 022 los retiró todos con su comentario, y salen de
# este registro. Los tres archivos siguen en disco con su historia.
HISTORIAS_DE_LA_SPEC_017 = {"base_y_catalogo": (143, 144), "borrador_clasificado": (145, 147),
                            "declarar_clasificado": (146,), "p4_clasifica": (148, 149), "guias_docentes": (150,),
                            "controles_y_privacidad": (155,), "humo_clasificacion": (156,)}
SPEC_017_DIR = "specs/017-clasificacion-y-sintesis/aceptacion"
SPEC_017 = tuple(f"{SPEC_017_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_017)
# Los quince archivos de la spec 018, con las historias que spec.md asigna a cada uno (T010 de su tasks.md).
HISTORIAS_DE_LA_SPEC_018 = {"activar_y_entrar": (163,), "archivos_de_enlaces": (168,),
                            "asignar_claves_de_prueba": (171,), "base_enlace": (157, 158, 159),
                            "enlace_que_no_sirve": (164,), "entorno_y_ramas": (169,), "generar_enlaces": (167,),
                            "humo_activacion": (174,), "ingreso_orienta": (166,), "migracion_y_publicacion": (173,),
                            "pantalla_activar": (162,), "privilegios_y_controles": (160, 172), "reemplazo": (165,),
                            "reenvio": (170,), "rutas_publicas": (161,)}
SPEC_018_DIR = "specs/018-activacion-por-enlace/aceptacion"
SPEC_018 = tuple(f"{SPEC_018_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_018)
# Los siete archivos de la spec 019, con las historias que spec.md asigna a cada uno (T010 de su tasks.md).
HISTORIAS_DE_LA_SPEC_019 = {"arranque_y_llegada": (190,), "p2_en_paralelo": (191,), "memoria_de_la_pestana": (192,),
                            "memoria_que_se_vacia": (193,), "precarga_del_menu": (194,), "esqueleto_p2": (195,),
                            "esqueleto_p5_p6_p7": (196,)}
SPEC_019_DIR = "specs/019-precarga-visual/aceptacion"
SPEC_019 = tuple(f"{SPEC_019_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_019)
# Los nueve archivos de la spec 020, con las historias que spec.md asigna a cada uno (T160 de su tasks.md).
HISTORIAS_DE_LA_SPEC_020 = {"cifras_con_su_unidad": (223,), "constancia_y_enlaces": (227, 228, 229), "coordinacion": (230,),
                            "documentos_y_guardas": (231, 232, 233), "franja_y_hallazgos": (220,), "leyendas": (222,),
                            "nivel_en_p3_y_constancia": (224,), "respuesta_de_la_meta_sin_excedente": (221,),
                            "siglas_y_export": (225, 226)}
SPEC_020_DIR = "specs/020-textos-sin-ia/aceptacion"
SPEC_020 = tuple(f"{SPEC_020_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_020)
# Los siete archivos de la spec 021, con las historias que spec.md asigna a cada uno (T230 de su tasks.md y, desde el
# 2026-12-11, T283 con barra_del_logro y US-300 de J-181).
HISTORIAS_DE_LA_SPEC_021 = {"descripcion_del_pi": (240, 241), "tabla_sola": (242,), "pestanas_por_pi": (243, 244),
                            "documentos": (245, 300), "columna_centrada": (246,), "cifras_junto_a_la_escritura": (247,),
                            "barra_del_logro": (300,)}
SPEC_021_DIR = "specs/021-p4-tabla-y-pestanas/aceptacion"
SPEC_021 = tuple(f"{SPEC_021_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_021)
# Los trece archivos de la spec 022, con las historias que spec.md asigna a cada uno (T310 de su tasks.md y, desde el
# 2026-12-11, r17_recuadro_sig con US-301 de J-185).
HISTORIAS_DE_LA_SPEC_022 = {"r18_curso_listo": (260, 261), "analisis_base": (262, 268),
                            "analisis_borrador_y_declaracion": (263, 264, 265), "analisis_vigencia": (266,),
                            "r18_descarga_oficial": (267,), "r18_plantilla": (269, 273),
                            "r18_hojas_oficiales": (270, 271, 272), "r18_marcas_y_constancia": (274, 276, 277, 278),
                            "r18_resumen_por_categorias": (275,), "p12_entrada_y_estados": (279, 280, 281, 286),
                            "p12_ayuda_y_analisis": (282, 283, 284, 285), "humo_r18_oficial": (287,),
                            "r17_recuadro_sig": (301,)}
SPEC_022_DIR = "specs/022-r18-oficial/aceptacion"
SPEC_022 = tuple(f"{SPEC_022_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_022)
# Los cuatro archivos de la spec 023, con las historias que spec.md asigna a cada uno (T402 de su tasks.md).
HISTORIAS_DE_LA_SPEC_023 = {"casilla_vacia": (289, 290, 298, 299), "sin_la_regla": (293, 295, 299),
                            "consejo_y_antes_de_subir": (291, 292), "regla_y_base": (294, 296, 297),
                            "aprobar_reglas": (310,)}
SPEC_023_DIR = "specs/023-notas-completas/aceptacion"
SPEC_023 = tuple(f"{SPEC_023_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_023)
# Los nueve archivos de la spec 024, con las historias que spec.md asigna a cada uno (T512 de su tasks.md). Los dos últimos son del Front
# (Vitest y Playwright) y aquí solo se registran.
HISTORIAS_DE_LA_SPEC_024 = {"parametro_so": (311,), "so_en_el_avance": (317,), "r17_por_so": (312,), "rubricas_del_so": (316,),
                            "zip_por_so": (313,), "zip_por_so_r18": (315,), "r18_por_so": (314,),
                            "pantalla_zip_por_so_en_p7": (318,), "enlace_r17_por_so": (319,)}
SPEC_024_DIR = "specs/024-entregables-por-so/aceptacion"
SPEC_024 = tuple(f"{SPEC_024_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_024)
# Los 26 archivos de la spec 025, con la historia que spec.md asigna a cada uno (T622 de su tasks.md). Los 15 primeros son de la
# entrega 1 (@corte1), los 8 siguientes de la entrega 2 (@corte2) y los 3 últimos de la enmienda del 2026-12-18 (T951), que van a la
# entrega 1 (@corte1).
HISTORIAS_DE_LA_SPEC_025 = {"ruta_4_con_r17": (320,), "ruta_2_cursos_que_coordina": (321,), "tarjeta_ahora": (322,),
                            "orden_de_los_pasos": (323,), "despues_le_toca": (324,), "estado_de_espera": (325,),
                            "estado_de_fin": (326,), "menu_con_mi_siguiente_paso": (327,), "conteo_del_menu": (328,),
                            "llegada_por_cuenta": (329,), "camino_de_4_pasos": (330,), "linea_del_paso": (331,),
                            "antes_de_declarar": (332,), "aviso_tras_declarar": (333,), "r18_paso_a_paso": (334,),
                            "registro_de_descargas_r17": (335,), "registro_de_descargas_r18": (336,), "lo_descargado": (337,),
                            "falta_descargarlo": (338,), "llegada_coordinacion_del_curso": (339,),
                            "tarjeta_de_la_carrera": (340,), "la_carrera": (341,), "llegada_del_director": (342,),
                            "r18_desde_p13": (381,), "r18_desde_p7": (382,), "r18_declarado_en_p12": (383,)}
SPEC_025_DIR = "specs/025-mi-siguiente-paso/aceptacion"
SPEC_025 = tuple(f"{SPEC_025_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_025)
# Los 19 archivos de la spec 026, con la historia que spec.md asigna a cada uno (T772 de su tasks.md), y el vigésimo, de la enmienda del
# 2026-12-24 (ABET-15, US-399). Los dos primeros van a pytest-bdd y los otros dieciocho a Vitest (@delegado_a_vitest).
HISTORIAS_DE_LA_SPEC_026 = {"ruta_28_del_profesor": (343,), "indicadores_de_la_ruta_28": (344,),
                            "menu_del_tablero_por_cuenta": (345,), "resumen_del_profesor": (346,),
                            "historico_de_una_linea": (347,), "curso_con_varios_profesores": (348,),
                            "curso_con_un_profesor": (349,), "historicos_en_graficos_pequenos": (350,),
                            "carrera_por_curso": (351,), "so_y_sus_indicadores": (352,), "carrera_con_un_curso": (353,),
                            "competencias_por_nivel_del_curso": (354,), "una_medida_una_vez": (355,),
                            "leyenda_del_estado": (356,), "titulos_con_la_conclusion": (357,),
                            "calificaciones_y_alumnos": (358,), "un_solo_indicador": (359,), "descripcion_de_so_y_pi": (360,),
                            "accesibilidad_del_tablero": (361,),
                            "curso_elegido_de_la_coordinacion": (399,)}
SPEC_026_DIR = "specs/026-tablero-por-rol/aceptacion"
SPEC_026 = tuple(f"{SPEC_026_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_026)
# Los 19 archivos de la spec 027, con la historia que spec.md asigna a cada uno (T862 de su tasks.md, y rubrica_de_medicion de la
# enmienda del 2026-12-18). Los cinco primeros van a
# pytest-bdd en el Back y los trece restantes a Vitest (@delegado_a_vitest).
HISTORIAS_DE_LA_SPEC_027 = {"ruta_32_de_los_evaluados": (362,),
                            "quien_cuenta_como_evaluado": (363,),
                            "plantilla_del_curso": (364,),
                            "ruta_33_guardar_el_avance": (365,),
                            "trabajos_en_la_ruta_17": (366,),
                            "trabajos_en_el_avance": (367,),
                            "entrada_a_trabajos": (368,),
                            "archivos_sueltos": (369,),
                            "zip_de_blackboard": (370,),
                            "de_quien_es_cada_archivo": (371,),
                            "numero_de_grupo": (372,),
                            "quien_falta": (373,),
                            "avisos_de_coherencia": (374,),
                            "indice_csv": (375,),
                            "paquete_ordenado": (376,),
                            "recuperar_con_el_indice": (377,),
                            "teclado_y_avisos": (378,),
                            "aviso_antes_de_salir": (379,),
                            "rubrica_de_medicion": (380,)}
SPEC_027_DIR = "specs/027-trabajos-de-los-alumnos/aceptacion"
SPEC_027 = tuple(f"{SPEC_027_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_027)
# Archivos de la spec 028 y sus historias, por entrega (T962 y T1005).
HISTORIAS_DE_LA_SPEC_028 = {"campana_en_la_cabecera": (384,),
                            "panel_con_los_pasos": (385,),
                            "enviar_recordatorio": (386,),
                            "recibir_recordatorio": (387,),
                            "recordar_desde_p7": (388,),
                            "fijar_fecha_limite": (389,),
                            "tono_por_fecha": (390,),
                            "privacidad_de_los_avisos": (391,),
                            "leer_la_conversacion": (392,),
                            "enviar_mensaje": (393,),
                            "pantalla_mensajes": (394,),
                            "consulta_periodica": (395,),
                            "mensajes_sin_leer": (396,),
                            "cambio_de_personas": (397,),
                            "conservacion_de_mensajes": (398,),
                            "hilo_con_la_carrera": (400,),
                            "escribir_en_el_hilo_con_la_carrera": (401,),
                            "pantalla_del_hilo_con_la_carrera": (402,),
                            "sin_leer_del_hilo_con_la_carrera": (403,),
                            "relevo_en_el_hilo_con_la_carrera": (404,),
                            "reserva_del_hilo_con_la_carrera": (405,)}
SPEC_028_DIR = "specs/028-avisos-y-mensajes/aceptacion"
SPEC_028 = tuple(f"{SPEC_028_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_028)
# Escenarios de la 017 que cubren una tarea sin historia (T041): llevan su @SC y ningún @US-NN.
SIN_HISTORIA = frozenset({"Los archivos de la 017 usan solo datos inventados"})
# Archivos sin Antecedentes (spec 007, FR-017). El esquema del lector de antes_de_subir.feature corre sin base y
# no hereda ninguna sesión, y cada escenario de rotulos_por_cuenta.feature escribe su propia sesión. En la spec 008,
# los escenarios de la siembra, la guía, la privacidad, la matriz y el sistema visual arman cada uno lo suyo.
SIN_ANTECEDENTES = frozenset({f"{SPEC_028_DIR}/pantalla_del_hilo_con_la_carrera.feature", ANTES_DE_SUBIR, ROTULOS, *(ruta for ruta in SPEC_008 if any(
    nombre in ruta for nombre in ("capacitacion_en_develop", "guia_y_privacidad", "matriz_cumplimiento",
                                  "sistema_visual")))} | {f"{SPEC_009_DIR}/pantalla_resumen_del_curso.feature"}
                     # Spec 014. Cada escenario de la identidad visual arma su propia sesión en el Front.
                     | set(SPEC_014)
                     # Spec 015. Cada escenario arma su propia sesión, su carga o su respuesta simulada.
                     | set(SPEC_015)
                     # Spec 016. Cada escenario arma su propia sesión, su base o su respuesta simulada.
                     | set(SPEC_016)
                     # Spec 017. Cada escenario arma su propia base, su sesión o su respuesta simulada.
                     | set(SPEC_017)
                     # Spec 018. Los tres archivos sin Antecedentes arman cada escenario por su cuenta: el ingreso en el Front, la
                     # migración con su base propia y la pantalla P11 con su respuesta simulada.
                     | {f"{SPEC_018_DIR}/{nombre}.feature" for nombre in ("ingreso_orienta", "migracion_y_publicacion",
                                                                          "pantalla_activar")}
                     # Spec 019. Solo p2_en_paralelo.feature trae Antecedentes; los otros seis arman cada escenario por su cuenta en el Front.
                     | {f"{SPEC_019_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_019
                        if nombre != "p2_en_paralelo"}
                     # Spec 020. Cada escenario arma su propia base, su respuesta simulada o su lectura de documentos.
                     | set(SPEC_020)
                     # Spec 021. Cada escenario arma su propia base, su respuesta simulada o su lectura de documentos.
                     | set(SPEC_021)
                     # Spec 022. Solo cuatro archivos traen Antecedentes (analisis_vigencia, r18_hojas_oficiales,
                     # r18_marcas_y_constancia y r18_resumen_por_categorias); en los otros ocho cada escenario arma su
                     # propia base, su libro, su respuesta simulada o su lectura de documentos.
                     | {f"{SPEC_022_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_022
                        if nombre not in ("analisis_vigencia", "r18_hojas_oficiales", "r18_marcas_y_constancia",
                                          "r18_resumen_por_categorias")}
                     # Spec 023. consejo_y_antes_de_subir.feature, regla_y_base.feature y aprobar_reglas.feature arman cada escenario por
                     # su cuenta, el primero en el Front y los otros con su propia base; casilla_vacia.feature y sin_la_regla.feature
                     # traen Antecedentes.
                     | {f"{SPEC_023_DIR}/{nombre}.feature" for nombre in ("consejo_y_antes_de_subir", "regla_y_base", "aprobar_reglas")}
                     # Spec 024. Solo r18_por_so.feature trae Antecedentes; en los otros ocho cada escenario arma su propia base,
                     # su .zip o su pantalla.
                     | {f"{SPEC_024_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_024 if nombre != "r18_por_so"}
                     # Spec 025. Ningún archivo trae Antecedentes: cada escenario arma su propia base, su sesión o su respuesta simulada.
                     | set(SPEC_025)
                     # Spec 026. Solo seis archivos traen Antecedentes (ruta_28_del_profesor, indicadores_de_la_ruta_28,
                     # curso_con_varios_profesores, carrera_por_curso, so_y_sus_indicadores y descripcion_de_so_y_pi); en los otros trece
                     # cada escenario arma su propia sesión o su respuesta simulada.
                     | {f"{SPEC_026_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_026
                        if nombre not in ("ruta_28_del_profesor", "indicadores_de_la_ruta_28", "curso_con_varios_profesores",
                                          "carrera_por_curso", "so_y_sus_indicadores", "descripcion_de_so_y_pi")}
                     # Spec 027. Los cinco archivos del Back traen Antecedentes con la sección 410 y sus variantes. Los catorce delegados a
                     # Vitest no, porque cada escenario arma su propia pantalla y su respuesta simulada.
                     | {f"{SPEC_027_DIR}/{nombre}.feature" for nombre in HISTORIAS_DE_LA_SPEC_027
                        if HISTORIAS_DE_LA_SPEC_027[nombre][0] > 366}
                     # Spec 028. Siete archivos no traen Antecedentes, porque cada escenario arma su propia base, su sesión o su
                     # respuesta simulada.
                     | {f"{SPEC_028_DIR}/{nombre}.feature" for nombre in (
                         "campana_en_la_cabecera", "panel_con_los_pasos", "recibir_recordatorio", "recordar_desde_p7",
                         "fijar_fecha_limite", "tono_por_fecha", "pantalla_mensajes")})


class _EscenariosDeCarga:
    """Funciones que scenarios() arma para carga.feature con la ruta relativa a la raíz."""

    scenarios(CARGA)


class _EscenariosDeR17:
    """Funciones que scenarios() arma para r17_constancia.feature con la ruta relativa a la raíz."""

    scenarios(R17)


class _EscenariosDeExports:
    """Funciones que scenarios() arma para exports_blackboard.feature (spec 003) con la ruta relativa a la raíz."""

    scenarios(EXPORTS)


class _EscenariosDeResultados:
    """Funciones que scenarios() arma para resultados.feature (spec 004) con la ruta relativa a la raíz."""

    scenarios(RESULTADOS)


class _EscenariosDeAlcance:
    """Funciones que scenarios() arma para alcance_y_privacidad.feature (spec 004) con la ruta relativa a la raíz."""

    scenarios(ALCANCE)


class _EscenariosDelSemaforo:
    """Funciones que scenarios() arma para semaforo.feature (spec 005) con la ruta relativa a la raíz."""

    scenarios(SPEC_005[0])


class _EscenariosDeLaDeclaracion:
    """Funciones que scenarios() arma para declaracion.feature (spec 005) con la ruta relativa a la raíz."""

    scenarios(SPEC_005[1])


class _EscenariosDelR17DesdeLaBase:
    """Funciones que scenarios() arma para r17_desde_la_base.feature (spec 005) con la ruta relativa a la raíz."""

    scenarios(SPEC_005[2])


class _EscenariosDeLaNavegacion:
    """Funciones que scenarios() arma para navegacion.feature (spec 005) con la ruta relativa a la raíz."""

    scenarios(SPEC_005[3])


class _EscenariosDeProgramacion:
    """Funciones que scenarios() arma para programacion_docente.feature (spec 006) con la ruta relativa a la raíz."""

    scenarios(PROGRAMACION)


class _EscenariosSinDocente:
    """Funciones que scenarios() arma para secciones_sin_docente.feature (spec 006) con la ruta relativa a la raíz."""

    scenarios(SIN_DOCENTE)


class _EscenariosDelSiguientePaso:
    """Funciones que scenarios() arma para siguiente_paso.feature (spec 007) con la ruta relativa a la raíz."""

    scenarios(SIGUIENTE_PASO)


class _EscenariosDeAntesDeSubir:
    """Funciones que scenarios() arma para antes_de_subir.feature (spec 007) con la ruta relativa a la raíz."""

    scenarios(ANTES_DE_SUBIR)


class _EscenariosDeQueCorregir:
    """Funciones que scenarios() arma para que_corregir.feature (spec 007) con la ruta relativa a la raíz."""

    scenarios(QUE_CORREGIR)


class _EscenariosDeRotulos:
    """Funciones que scenarios() arma para rotulos_por_cuenta.feature (spec 007) con la ruta relativa a la raíz."""

    scenarios(ROTULOS)


class _EscenariosDelAvance:
    """Funciones que scenarios() arma para avance_del_registro.feature (spec 007) con la ruta relativa a la raíz."""

    scenarios(AVANCE)


class _EscenariosDeCatalogoIndustrial:
    """Funciones que scenarios() arma para catalogo_industrial.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/catalogo_industrial.feature")


class _EscenariosDeAlcanceCoordinacion:
    """Funciones que scenarios() arma para alcance_coordinacion.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/alcance_coordinacion.feature")


class _EscenariosDePeriodoElegido:
    """Funciones que scenarios() arma para periodo_elegido.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/periodo_elegido.feature")


class _EscenariosDeExportsCapacitacion:
    """Funciones que scenarios() arma para exports_capacitacion.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/exports_capacitacion.feature")


class _EscenariosDeCargaQuimica:
    """Funciones que scenarios() arma para carga_quimica.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/carga_quimica.feature")


class _EscenariosDeR17Industrial:
    """Funciones que scenarios() arma para r17_industrial.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/r17_industrial.feature")


class _EscenariosDeAvanceDelCurso:
    """Funciones que scenarios() arma para avance_del_curso.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/avance_del_curso.feature")


class _EscenariosDeSistemaVisual:
    """Funciones que scenarios() arma para sistema_visual.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/sistema_visual.feature")


class _EscenariosDeEnsayoYConciliacion:
    """Funciones que scenarios() arma para ensayo_y_conciliacion.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/ensayo_y_conciliacion.feature")


class _EscenariosDeCapacitacionEnDevelop:
    """Funciones que scenarios() arma para capacitacion_en_develop.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/capacitacion_en_develop.feature")


class _EscenariosDeGuiaYPrivacidad:
    """Funciones que scenarios() arma para guia_y_privacidad.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/guia_y_privacidad.feature")


class _EscenariosDeMatrizCumplimiento:
    """Funciones que scenarios() arma para matriz_cumplimiento.feature (spec 008) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_008_DIR}/matriz_cumplimiento.feature")


class _EscenariosDelResumenDelCurso:
    """Funciones que scenarios() arma para resumen_del_curso.feature (spec 009) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_009_DIR}/resumen_del_curso.feature")


class _EscenariosDeLaPantallaDelResumen:
    """Funciones que scenarios() arma para pantalla_resumen_del_curso.feature (spec 009) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_009_DIR}/pantalla_resumen_del_curso.feature")


class _EscenariosDeLaConciliacionDelCurso:
    """Funciones que scenarios() arma para conciliacion_del_curso.feature (spec 009) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_009_DIR}/conciliacion_del_curso.feature")


class _EscenariosDeNombreEnLaBase:
    """Funciones que scenarios() arma para nombre_en_la_base.feature (spec 010) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_010_DIR}/nombre_en_la_base.feature")


class _EscenariosDeProgramacionConNombre:
    """Funciones que scenarios() arma para programacion_con_nombre.feature (spec 010) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_010_DIR}/programacion_con_nombre.feature")


class _EscenariosDeProfesoresEnElR17:
    """Funciones que scenarios() arma para profesores_en_el_r17.feature (spec 010) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_010_DIR}/profesores_en_el_r17.feature")


class _EscenariosDePrivacidadDelNombre:
    """Funciones que scenarios() arma para privacidad_del_nombre.feature (spec 010) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_010_DIR}/privacidad_del_nombre.feature")


class _EscenariosDeIdentidadVisual:
    """Funciones que scenarios() arma para identidad_visual.feature (spec 014) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_014_DIR}/identidad_visual.feature")


class _EscenariosDelEncabezadoUlima:
    """Funciones que scenarios() arma para encabezado_ulima.feature (spec 014) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_014_DIR}/encabezado_ulima.feature")


class _EscenariosDePantallasUlima:
    """Funciones que scenarios() arma para pantallas_ulima.feature (spec 014) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_014_DIR}/pantallas_ulima.feature")


class _EscenariosDeLaTarjetaDeIngreso:
    """Funciones que scenarios() arma para tarjeta_de_ingreso.feature (spec 014, enmienda del 2026-12-10) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_014_DIR}/tarjeta_de_ingreso.feature")


class _EscenariosDeAlumnosParaLaMeta:
    """Funciones que scenarios() arma para alumnos_para_la_meta.feature (spec 015) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_015_DIR}/alumnos_para_la_meta.feature")


class _EscenariosDeLaRespuestaDeLaMeta:
    """Funciones que scenarios() arma para respuesta_de_la_meta.feature (spec 015) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_015_DIR}/respuesta_de_la_meta.feature")


class _EscenariosDeAlumnosQueNoCuentan:
    """Funciones que scenarios() arma para alumnos_que_no_cuentan.feature (spec 015) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_015_DIR}/alumnos_que_no_cuentan.feature")


class _EscenariosDeLaMetaEnMisLogros:
    """Funciones que scenarios() arma para meta_en_mis_logros.feature (spec 015) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_015_DIR}/meta_en_mis_logros.feature")


class _EscenariosDeLaDescargaDelR18:
    """Funciones que scenarios() arma para r18_descarga.feature (spec 016) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_016_DIR}/r18_descarga.feature")


class _EscenariosDeLaCoordinacionQueDicta:
    """Funciones que scenarios() arma para coordinacion_que_dicta.feature (spec 016) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_016_DIR}/coordinacion_que_dicta.feature")


class _EscenariosDeSubirDesdeP2:
    """Funciones que scenarios() arma para subir_desde_p2.feature (spec 016) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_016_DIR}/subir_desde_p2.feature")


class _EscenariosDeLaPuestaEnMarcha:
    """Funciones que scenarios() arma para puesta_en_marcha_ambiental.feature (spec 016)."""

    scenarios(f"{SPEC_016_DIR}/puesta_en_marcha_ambiental.feature")


class _EscenariosDelHumoConLaCuentaDelDirector:
    """Funciones que scenarios() arma para humo_con_la_cuenta_del_director.feature (spec 016)."""

    scenarios(f"{SPEC_016_DIR}/humo_con_la_cuenta_del_director.feature")


class _EscenariosDeBaseYCatalogo:
    """Funciones que scenarios() arma para base_y_catalogo.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/base_y_catalogo.feature")


class _EscenariosDeBorradorClasificado:
    """Funciones que scenarios() arma para borrador_clasificado.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/borrador_clasificado.feature")


class _EscenariosDeDeclararClasificado:
    """Funciones que scenarios() arma para declarar_clasificado.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/declarar_clasificado.feature")


class _EscenariosDeP4Clasifica:
    """Funciones que scenarios() arma para p4_clasifica.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/p4_clasifica.feature")


class _EscenariosDeGuiasDocentes:
    """Funciones que scenarios() arma para guias_docentes.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/guias_docentes.feature")


class _EscenariosDeControlesYPrivacidad:
    """Funciones que scenarios() arma para controles_y_privacidad.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/controles_y_privacidad.feature")


class _EscenariosDeHumoClasificacion:
    """Funciones que scenarios() arma para humo_clasificacion.feature (spec 017) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_017_DIR}/humo_clasificacion.feature")


class _EscenariosDeActivarYEntrar:
    """Funciones que scenarios() arma para activar_y_entrar.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/activar_y_entrar.feature")

class _EscenariosDeArchivosDeEnlaces:
    """Funciones que scenarios() arma para archivos_de_enlaces.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/archivos_de_enlaces.feature")

class _EscenariosDeAsignarClavesDePrueba:
    """Funciones que scenarios() arma para asignar_claves_de_prueba.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/asignar_claves_de_prueba.feature")

class _EscenariosDeBaseEnlace:
    """Funciones que scenarios() arma para base_enlace.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/base_enlace.feature")

class _EscenariosDeEnlaceQueNoSirve:
    """Funciones que scenarios() arma para enlace_que_no_sirve.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/enlace_que_no_sirve.feature")

class _EscenariosDeEntornoYRamas:
    """Funciones que scenarios() arma para entorno_y_ramas.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/entorno_y_ramas.feature")

class _EscenariosDeGenerarEnlaces:
    """Funciones que scenarios() arma para generar_enlaces.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/generar_enlaces.feature")

class _EscenariosDeHumoActivacion:
    """Funciones que scenarios() arma para humo_activacion.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/humo_activacion.feature")

class _EscenariosDeIngresoOrienta:
    """Funciones que scenarios() arma para ingreso_orienta.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/ingreso_orienta.feature")

class _EscenariosDeMigracionYPublicacion:
    """Funciones que scenarios() arma para migracion_y_publicacion.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/migracion_y_publicacion.feature")

class _EscenariosDePantallaActivar:
    """Funciones que scenarios() arma para pantalla_activar.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/pantalla_activar.feature")

class _EscenariosDePrivilegiosYControles:
    """Funciones que scenarios() arma para privilegios_y_controles.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/privilegios_y_controles.feature")

class _EscenariosDeReemplazo:
    """Funciones que scenarios() arma para reemplazo.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/reemplazo.feature")

class _EscenariosDeReenvio:
    """Funciones que scenarios() arma para reenvio.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/reenvio.feature")

class _EscenariosDeRutasPublicas:
    """Funciones que scenarios() arma para rutas_publicas.feature (spec 018) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_018_DIR}/rutas_publicas.feature")


class _EscenariosDeArranqueYLlegada:
    """Funciones que scenarios() arma para arranque_y_llegada.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/arranque_y_llegada.feature")


class _EscenariosDeP2EnParalelo:
    """Funciones que scenarios() arma para p2_en_paralelo.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/p2_en_paralelo.feature")


class _EscenariosDeMemoriaDeLaPestana:
    """Funciones que scenarios() arma para memoria_de_la_pestana.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/memoria_de_la_pestana.feature")


class _EscenariosDeMemoriaQueSeVacia:
    """Funciones que scenarios() arma para memoria_que_se_vacia.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/memoria_que_se_vacia.feature")


class _EscenariosDePrecargaDelMenu:
    """Funciones que scenarios() arma para precarga_del_menu.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/precarga_del_menu.feature")


class _EscenariosDeEsqueletoP2:
    """Funciones que scenarios() arma para esqueleto_p2.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/esqueleto_p2.feature")


class _EscenariosDeEsqueletoP5P6P7:
    """Funciones que scenarios() arma para esqueleto_p5_p6_p7.feature (spec 019) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_019_DIR}/esqueleto_p5_p6_p7.feature")


class _EscenariosDeCifrasConSuUnidad:
    """Funciones que scenarios() arma para cifras_con_su_unidad.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/cifras_con_su_unidad.feature")


class _EscenariosDeConstanciaYEnlaces:
    """Funciones que scenarios() arma para constancia_y_enlaces.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/constancia_y_enlaces.feature")


class _EscenariosDeCoordinacion:
    """Funciones que scenarios() arma para coordinacion.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/coordinacion.feature")


class _EscenariosDeDocumentosYGuardas:
    """Funciones que scenarios() arma para documentos_y_guardas.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/documentos_y_guardas.feature")


class _EscenariosDeFranjaYHallazgos:
    """Funciones que scenarios() arma para franja_y_hallazgos.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/franja_y_hallazgos.feature")


class _EscenariosDeLeyendas:
    """Funciones que scenarios() arma para leyendas.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/leyendas.feature")


class _EscenariosDeNivelEnP3YConstancia:
    """Funciones que scenarios() arma para nivel_en_p3_y_constancia.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/nivel_en_p3_y_constancia.feature")


class _EscenariosDeRespuestaDeLaMetaSinExcedente:
    """Funciones que scenarios() arma para respuesta_de_la_meta_sin_excedente.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/respuesta_de_la_meta_sin_excedente.feature")


class _EscenariosDeSiglasYExport:
    """Funciones que scenarios() arma para siglas_y_export.feature (spec 020) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_020_DIR}/siglas_y_export.feature")


class _EscenariosDeDescripcionDelPi:
    """Funciones que scenarios() arma para descripcion_del_pi.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/descripcion_del_pi.feature")


class _EscenariosDeTablaSola:
    """Funciones que scenarios() arma para tabla_sola.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/tabla_sola.feature")


class _EscenariosDePestanasPorPi:
    """Funciones que scenarios() arma para pestanas_por_pi.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/pestanas_por_pi.feature")


class _EscenariosDeDocumentos021:
    """Funciones que scenarios() arma para documentos.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/documentos.feature")


class _EscenariosDeColumnaCentrada:
    """Funciones que scenarios() arma para columna_centrada.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/columna_centrada.feature")


class _EscenariosDeCifrasJuntoALaEscritura:
    """Funciones que scenarios() arma para cifras_junto_a_la_escritura.feature (spec 021) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/cifras_junto_a_la_escritura.feature")


class _EscenariosDeBarraDelLogro:
    """Funciones que scenarios() arma para barra_del_logro.feature (spec 021, J-181) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_021_DIR}/barra_del_logro.feature")


class _EscenariosDeR18CursoListo:
    """Funciones que scenarios() arma para r18_curso_listo.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_curso_listo.feature")


class _EscenariosDeAnalisisBase:
    """Funciones que scenarios() arma para analisis_base.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/analisis_base.feature")


class _EscenariosDeAnalisisBorradorYDeclaracion:
    """Funciones que scenarios() arma para analisis_borrador_y_declaracion.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/analisis_borrador_y_declaracion.feature")


class _EscenariosDeAnalisisVigencia:
    """Funciones que scenarios() arma para analisis_vigencia.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/analisis_vigencia.feature")


class _EscenariosDeR18DescargaOficial:
    """Funciones que scenarios() arma para r18_descarga_oficial.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_descarga_oficial.feature")


class _EscenariosDeR18Plantilla:
    """Funciones que scenarios() arma para r18_plantilla.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_plantilla.feature")


class _EscenariosDeR18HojasOficiales:
    """Funciones que scenarios() arma para r18_hojas_oficiales.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_hojas_oficiales.feature")


class _EscenariosDeR18MarcasYConstancia:
    """Funciones que scenarios() arma para r18_marcas_y_constancia.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_marcas_y_constancia.feature")


class _EscenariosDeR18ResumenPorCategorias:
    """Funciones que scenarios() arma para r18_resumen_por_categorias.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r18_resumen_por_categorias.feature")


class _EscenariosDeP12EntradaYEstados:
    """Funciones que scenarios() arma para p12_entrada_y_estados.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/p12_entrada_y_estados.feature")


class _EscenariosDeP12AyudaYAnalisis:
    """Funciones que scenarios() arma para p12_ayuda_y_analisis.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/p12_ayuda_y_analisis.feature")


class _EscenariosDeHumoR18Oficial:
    """Funciones que scenarios() arma para humo_r18_oficial.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/humo_r18_oficial.feature")


class _EscenariosDeR17RecuadroSig:
    """Funciones que scenarios() arma para r17_recuadro_sig.feature (spec 022) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_022_DIR}/r17_recuadro_sig.feature")


class _EscenariosDeCasillaVacia:
    """Funciones que scenarios() arma para casilla_vacia.feature (spec 023) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_023_DIR}/casilla_vacia.feature")


class _EscenariosSinLaRegla:
    """Funciones que scenarios() arma para sin_la_regla.feature (spec 023) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_023_DIR}/sin_la_regla.feature")


class _EscenariosDeConsejoYAntesDeSubir:
    """Funciones que scenarios() arma para consejo_y_antes_de_subir.feature (spec 023) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_023_DIR}/consejo_y_antes_de_subir.feature")


class _EscenariosDeReglaYBase:
    """Funciones que scenarios() arma para regla_y_base.feature (spec 023) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_023_DIR}/regla_y_base.feature")


class _EscenariosDeAprobarReglas:
    """Funciones que scenarios() arma para aprobar_reglas.feature (spec 023, enmienda del 2026-12-14) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_023_DIR}/aprobar_reglas.feature")



class _EscenariosDeParametroSo024:
    """Funciones que scenarios() arma para parametro_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/parametro_so.feature")


class _EscenariosDeSoEnElAvance024:
    """Funciones que scenarios() arma para so_en_el_avance.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/so_en_el_avance.feature")


class _EscenariosDeR17PorSo024:
    """Funciones que scenarios() arma para r17_por_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/r17_por_so.feature")


class _EscenariosDeRubricasDelSo024:
    """Funciones que scenarios() arma para rubricas_del_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/rubricas_del_so.feature")


class _EscenariosDeZipPorSo024:
    """Funciones que scenarios() arma para zip_por_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/zip_por_so.feature")


class _EscenariosDeZipPorSoR18024:
    """Funciones que scenarios() arma para zip_por_so_r18.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/zip_por_so_r18.feature")


class _EscenariosDeR18PorSo024:
    """Funciones que scenarios() arma para r18_por_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/r18_por_so.feature")


class _EscenariosDePantallaZipPorSoEnP7024:
    """Funciones que scenarios() arma para pantalla_zip_por_so_en_p7.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/pantalla_zip_por_so_en_p7.feature")


class _EscenariosDeEnlaceR17PorSo024:
    """Funciones que scenarios() arma para enlace_r17_por_so.feature (spec 024) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_024_DIR}/enlace_r17_por_so.feature")


class _EscenariosDeRuta4ConR17025:
    """Funciones que scenarios() arma para ruta_4_con_r17.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/ruta_4_con_r17.feature")


class _EscenariosDeRuta2CursosQueCoordina025:
    """Funciones que scenarios() arma para ruta_2_cursos_que_coordina.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/ruta_2_cursos_que_coordina.feature")


class _EscenariosDeTarjetaAhora025:
    """Funciones que scenarios() arma para tarjeta_ahora.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/tarjeta_ahora.feature")


class _EscenariosDeOrdenDeLosPasos025:
    """Funciones que scenarios() arma para orden_de_los_pasos.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/orden_de_los_pasos.feature")


class _EscenariosDeDespuesLeToca025:
    """Funciones que scenarios() arma para despues_le_toca.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/despues_le_toca.feature")


class _EscenariosDeEstadoDeEspera025:
    """Funciones que scenarios() arma para estado_de_espera.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/estado_de_espera.feature")


class _EscenariosDeEstadoDeFin025:
    """Funciones que scenarios() arma para estado_de_fin.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/estado_de_fin.feature")


class _EscenariosDeMenuConMiSiguientePaso025:
    """Funciones que scenarios() arma para menu_con_mi_siguiente_paso.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/menu_con_mi_siguiente_paso.feature")


class _EscenariosDeConteoDelMenu025:
    """Funciones que scenarios() arma para conteo_del_menu.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/conteo_del_menu.feature")


class _EscenariosDeLlegadaPorCuenta025:
    """Funciones que scenarios() arma para llegada_por_cuenta.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/llegada_por_cuenta.feature")


class _EscenariosDeCaminoDe4Pasos025:
    """Funciones que scenarios() arma para camino_de_4_pasos.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/camino_de_4_pasos.feature")


class _EscenariosDeLineaDelPaso025:
    """Funciones que scenarios() arma para linea_del_paso.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/linea_del_paso.feature")


class _EscenariosDeAntesDeDeclarar025:
    """Funciones que scenarios() arma para antes_de_declarar.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/antes_de_declarar.feature")


class _EscenariosDeAvisoTrasDeclarar025:
    """Funciones que scenarios() arma para aviso_tras_declarar.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/aviso_tras_declarar.feature")


class _EscenariosDeR18PasoAPaso025:
    """Funciones que scenarios() arma para r18_paso_a_paso.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/r18_paso_a_paso.feature")


class _EscenariosDeRegistroDeDescargasR17025:
    """Funciones que scenarios() arma para registro_de_descargas_r17.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/registro_de_descargas_r17.feature")


class _EscenariosDeRegistroDeDescargasR18025:
    """Funciones que scenarios() arma para registro_de_descargas_r18.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/registro_de_descargas_r18.feature")


class _EscenariosDeLoDescargado025:
    """Funciones que scenarios() arma para lo_descargado.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/lo_descargado.feature")


class _EscenariosDeFaltaDescargarlo025:
    """Funciones que scenarios() arma para falta_descargarlo.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/falta_descargarlo.feature")


class _EscenariosDeLlegadaCoordinacionDelCurso025:
    """Funciones que scenarios() arma para llegada_coordinacion_del_curso.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/llegada_coordinacion_del_curso.feature")


class _EscenariosDeTarjetaDeLaCarrera025:
    """Funciones que scenarios() arma para tarjeta_de_la_carrera.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/tarjeta_de_la_carrera.feature")


class _EscenariosDeLaCarrera025:
    """Funciones que scenarios() arma para la_carrera.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/la_carrera.feature")


class _EscenariosDeLlegadaDelDirector025:
    """Funciones que scenarios() arma para llegada_del_director.feature (spec 025) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/llegada_del_director.feature")


class _EscenariosDeR18DesdeP13025:
    """Funciones que scenarios() arma para r18_desde_p13.feature (spec 025, enmienda del 2026-12-18) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/r18_desde_p13.feature")


class _EscenariosDeR18DesdeP7025:
    """Funciones que scenarios() arma para r18_desde_p7.feature (spec 025, enmienda del 2026-12-18) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/r18_desde_p7.feature")


class _EscenariosDeR18DeclaradoEnP12025:
    """Funciones que scenarios() arma para r18_declarado_en_p12.feature (spec 025, enmienda del 2026-12-18) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_025_DIR}/r18_declarado_en_p12.feature")


class _EscenariosDeRuta28DelProfesor026:
    """Funciones que scenarios() arma para ruta_28_del_profesor.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/ruta_28_del_profesor.feature")


class _EscenariosDeIndicadoresDeLaRuta28026:
    """Funciones que scenarios() arma para indicadores_de_la_ruta_28.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/indicadores_de_la_ruta_28.feature")


class _EscenariosDeMenuDelTableroPorCuenta026:
    """Funciones que scenarios() arma para menu_del_tablero_por_cuenta.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/menu_del_tablero_por_cuenta.feature")


class _EscenariosDeResumenDelProfesor026:
    """Funciones que scenarios() arma para resumen_del_profesor.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/resumen_del_profesor.feature")


class _EscenariosDeHistoricoDeUnaLinea026:
    """Funciones que scenarios() arma para historico_de_una_linea.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/historico_de_una_linea.feature")


class _EscenariosDeCursoConVariosProfesores026:
    """Funciones que scenarios() arma para curso_con_varios_profesores.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/curso_con_varios_profesores.feature")


class _EscenariosDeCursoConUnProfesor026:
    """Funciones que scenarios() arma para curso_con_un_profesor.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/curso_con_un_profesor.feature")


class _EscenariosDeHistoricosEnGraficosPequenos026:
    """Funciones que scenarios() arma para historicos_en_graficos_pequenos.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/historicos_en_graficos_pequenos.feature")


class _EscenariosDeCarreraPorCurso026:
    """Funciones que scenarios() arma para carrera_por_curso.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/carrera_por_curso.feature")


class _EscenariosDeSoYSusIndicadores026:
    """Funciones que scenarios() arma para so_y_sus_indicadores.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/so_y_sus_indicadores.feature")


class _EscenariosDeCarreraConUnCurso026:
    """Funciones que scenarios() arma para carrera_con_un_curso.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/carrera_con_un_curso.feature")


class _EscenariosDeCompetenciasPorNivelDelCurso026:
    """Funciones que scenarios() arma para competencias_por_nivel_del_curso.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/competencias_por_nivel_del_curso.feature")


class _EscenariosDeUnaMedidaUnaVez026:
    """Funciones que scenarios() arma para una_medida_una_vez.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/una_medida_una_vez.feature")


class _EscenariosDeLeyendaDelEstado026:
    """Funciones que scenarios() arma para leyenda_del_estado.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/leyenda_del_estado.feature")


class _EscenariosDeTitulosConLaConclusion026:
    """Funciones que scenarios() arma para titulos_con_la_conclusion.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/titulos_con_la_conclusion.feature")


class _EscenariosDeCalificacionesYAlumnos026:
    """Funciones que scenarios() arma para calificaciones_y_alumnos.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/calificaciones_y_alumnos.feature")


class _EscenariosDeUnSoloIndicador026:
    """Funciones que scenarios() arma para un_solo_indicador.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/un_solo_indicador.feature")


class _EscenariosDeDescripcionDeSoYPi026:
    """Funciones que scenarios() arma para descripcion_de_so_y_pi.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/descripcion_de_so_y_pi.feature")


class _EscenariosDeAccesibilidadDelTablero026:
    """Funciones que scenarios() arma para accesibilidad_del_tablero.feature (spec 026) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/accesibilidad_del_tablero.feature")


class _EscenariosDeCursoElegidoDeLaCoordinacion026:
    """Funciones que scenarios() arma para curso_elegido_de_la_coordinacion.feature (spec 026, enmienda del 2026-12-24) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_026_DIR}/curso_elegido_de_la_coordinacion.feature")


class _EscenariosDeRuta32DeLosEvaluados027:
    """Funciones que scenarios() arma para ruta_32_de_los_evaluados.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/ruta_32_de_los_evaluados.feature")


class _EscenariosDeQuienCuentaComoEvaluado027:
    """Funciones que scenarios() arma para quien_cuenta_como_evaluado.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/quien_cuenta_como_evaluado.feature")


class _EscenariosDePlantillaDelCurso027:
    """Funciones que scenarios() arma para plantilla_del_curso.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/plantilla_del_curso.feature")


class _EscenariosDeRuta33GuardarElAvance027:
    """Funciones que scenarios() arma para ruta_33_guardar_el_avance.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/ruta_33_guardar_el_avance.feature")


class _EscenariosDeTrabajosEnLaRuta17027:
    """Funciones que scenarios() arma para trabajos_en_la_ruta_17.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/trabajos_en_la_ruta_17.feature")


class _EscenariosDeTrabajosEnElAvance027:
    """Funciones que scenarios() arma para trabajos_en_el_avance.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/trabajos_en_el_avance.feature")


class _EscenariosDeEntradaATrabajos027:
    """Funciones que scenarios() arma para entrada_a_trabajos.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/entrada_a_trabajos.feature")


class _EscenariosDeArchivosSueltos027:
    """Funciones que scenarios() arma para archivos_sueltos.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/archivos_sueltos.feature")


class _EscenariosDeZipDeBlackboard027:
    """Funciones que scenarios() arma para zip_de_blackboard.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/zip_de_blackboard.feature")


class _EscenariosDeDeQuienEsCadaArchivo027:
    """Funciones que scenarios() arma para de_quien_es_cada_archivo.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/de_quien_es_cada_archivo.feature")


class _EscenariosDeNumeroDeGrupo027:
    """Funciones que scenarios() arma para numero_de_grupo.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/numero_de_grupo.feature")


class _EscenariosDeQuienFalta027:
    """Funciones que scenarios() arma para quien_falta.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/quien_falta.feature")


class _EscenariosDeAvisosDeCoherencia027:
    """Funciones que scenarios() arma para avisos_de_coherencia.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/avisos_de_coherencia.feature")


class _EscenariosDeIndiceCsv027:
    """Funciones que scenarios() arma para indice_csv.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/indice_csv.feature")


class _EscenariosDePaqueteOrdenado027:
    """Funciones que scenarios() arma para paquete_ordenado.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/paquete_ordenado.feature")


class _EscenariosDeRecuperarConElIndice027:
    """Funciones que scenarios() arma para recuperar_con_el_indice.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/recuperar_con_el_indice.feature")


class _EscenariosDeTecladoYAvisos027:
    """Funciones que scenarios() arma para teclado_y_avisos.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/teclado_y_avisos.feature")


class _EscenariosDeAvisoAntesDeSalir027:
    """Funciones que scenarios() arma para aviso_antes_de_salir.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/aviso_antes_de_salir.feature")


class _EscenariosDeRubricaDeMedicion027:
    """Funciones que scenarios() arma para rubrica_de_medicion.feature (spec 027) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_027_DIR}/rubrica_de_medicion.feature")


class _EscenariosDeCampanaEnLaCabecera028:
    """Funciones que scenarios() arma para campana_en_la_cabecera.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/campana_en_la_cabecera.feature")


class _EscenariosDePanelConLosPasos028:
    """Funciones que scenarios() arma para panel_con_los_pasos.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/panel_con_los_pasos.feature")


class _EscenariosDeEnviarRecordatorio028:
    """Funciones que scenarios() arma para enviar_recordatorio.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/enviar_recordatorio.feature")


class _EscenariosDeRecibirRecordatorio028:
    """Funciones que scenarios() arma para recibir_recordatorio.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/recibir_recordatorio.feature")


class _EscenariosDeRecordarDesdeP7028:
    """Funciones que scenarios() arma para recordar_desde_p7.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/recordar_desde_p7.feature")


class _EscenariosDeFijarFechaLimite028:
    """Funciones que scenarios() arma para fijar_fecha_limite.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/fijar_fecha_limite.feature")


class _EscenariosDeTonoPorFecha028:
    """Funciones que scenarios() arma para tono_por_fecha.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/tono_por_fecha.feature")


class _EscenariosDePrivacidadDeLosAvisos028:
    """Funciones que scenarios() arma para privacidad_de_los_avisos.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/privacidad_de_los_avisos.feature")


class _EscenariosDeLeerLaConversacion028:
    """Funciones que scenarios() arma para leer_la_conversacion.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/leer_la_conversacion.feature")


class _EscenariosDeEnviarMensaje028:
    """Funciones que scenarios() arma para enviar_mensaje.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/enviar_mensaje.feature")


class _EscenariosDePantallaMensajes028:
    """Funciones que scenarios() arma para pantalla_mensajes.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/pantalla_mensajes.feature")


class _EscenariosDeConsultaPeriodica028:
    """Funciones que scenarios() arma para consulta_periodica.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/consulta_periodica.feature")


class _EscenariosDeMensajesSinLeer028:
    """Funciones que scenarios() arma para mensajes_sin_leer.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/mensajes_sin_leer.feature")


class _EscenariosDeCambioDePersonas028:
    """Funciones que scenarios() arma para cambio_de_personas.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/cambio_de_personas.feature")


class _EscenariosDeConservacionDeMensajes028:
    """Funciones que scenarios() arma para conservacion_de_mensajes.feature (spec 028) con la ruta relativa a la raíz."""

    scenarios(f"{SPEC_028_DIR}/conservacion_de_mensajes.feature")


class _EscenariosDeHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/hilo_con_la_carrera.feature")


class _EscenariosDeEscribirEnElHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/escribir_en_el_hilo_con_la_carrera.feature")


class _EscenariosDePantallaDelHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/pantalla_del_hilo_con_la_carrera.feature")


class _EscenariosDeSinLeerDelHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/sin_leer_del_hilo_con_la_carrera.feature")


class _EscenariosDeRelevoEnElHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/relevo_en_el_hilo_con_la_carrera.feature")


class _EscenariosDeReservaDelHiloConLaCarrera028:
    scenarios(f"{SPEC_028_DIR}/reserva_del_hilo_con_la_carrera.feature")


_ARMADAS = {CARGA: _EscenariosDeCarga, R17: _EscenariosDeR17, EXPORTS: _EscenariosDeExports,
            RESULTADOS: _EscenariosDeResultados, ALCANCE: _EscenariosDeAlcance,
            **dict(zip(SPEC_005, (_EscenariosDelSemaforo, _EscenariosDeLaDeclaracion, _EscenariosDelR17DesdeLaBase,
                                  _EscenariosDeLaNavegacion), strict=True)),
            PROGRAMACION: _EscenariosDeProgramacion, SIN_DOCENTE: _EscenariosSinDocente,
            SIGUIENTE_PASO: _EscenariosDelSiguientePaso, ANTES_DE_SUBIR: _EscenariosDeAntesDeSubir,
            QUE_CORREGIR: _EscenariosDeQueCorregir, ROTULOS: _EscenariosDeRotulos, AVANCE: _EscenariosDelAvance,
            **{ruta: clase for ruta, clase in zip(SPEC_008, (_EscenariosDeCatalogoIndustrial, _EscenariosDeAlcanceCoordinacion, _EscenariosDePeriodoElegido, _EscenariosDeExportsCapacitacion, _EscenariosDeCargaQuimica, _EscenariosDeR17Industrial, _EscenariosDeAvanceDelCurso, _EscenariosDeSistemaVisual, _EscenariosDeEnsayoYConciliacion, _EscenariosDeCapacitacionEnDevelop, _EscenariosDeGuiaYPrivacidad, _EscenariosDeMatrizCumplimiento), strict=True)},
            **dict(zip(SPEC_009, (_EscenariosDelResumenDelCurso, _EscenariosDeLaPantallaDelResumen,
                                  _EscenariosDeLaConciliacionDelCurso), strict=True)),
            **dict(zip(SPEC_010, (_EscenariosDeNombreEnLaBase, _EscenariosDeProgramacionConNombre,
                                  _EscenariosDeProfesoresEnElR17, _EscenariosDePrivacidadDelNombre), strict=True)),
            **dict(zip(SPEC_014, (_EscenariosDeIdentidadVisual, _EscenariosDelEncabezadoUlima,
                                  _EscenariosDePantallasUlima, _EscenariosDeLaTarjetaDeIngreso), strict=True)),
            **dict(zip(SPEC_015, (_EscenariosDeAlumnosParaLaMeta, _EscenariosDeLaRespuestaDeLaMeta,
                                  _EscenariosDeAlumnosQueNoCuentan, _EscenariosDeLaMetaEnMisLogros), strict=True)),
            **dict(zip(SPEC_016, (_EscenariosDeLaDescargaDelR18,
                                  _EscenariosDeLaCoordinacionQueDicta, _EscenariosDeSubirDesdeP2,
                                  _EscenariosDeLaPuestaEnMarcha, _EscenariosDelHumoConLaCuentaDelDirector),
                       strict=True)),
            **dict(zip(SPEC_017, (_EscenariosDeBaseYCatalogo, _EscenariosDeBorradorClasificado,
                                  _EscenariosDeDeclararClasificado, _EscenariosDeP4Clasifica,
                                  _EscenariosDeGuiasDocentes,
                                  _EscenariosDeControlesYPrivacidad, _EscenariosDeHumoClasificacion), strict=True)),
            **dict(zip(SPEC_018, (_EscenariosDeActivarYEntrar, _EscenariosDeArchivosDeEnlaces,
                                  _EscenariosDeAsignarClavesDePrueba, _EscenariosDeBaseEnlace,
                                  _EscenariosDeEnlaceQueNoSirve, _EscenariosDeEntornoYRamas,
                                  _EscenariosDeGenerarEnlaces, _EscenariosDeHumoActivacion,
                                  _EscenariosDeIngresoOrienta, _EscenariosDeMigracionYPublicacion,
                                  _EscenariosDePantallaActivar, _EscenariosDePrivilegiosYControles,
                                  _EscenariosDeReemplazo, _EscenariosDeReenvio,
                                  _EscenariosDeRutasPublicas), strict=True)),
            **dict(zip(SPEC_019, (_EscenariosDeArranqueYLlegada, _EscenariosDeP2EnParalelo, _EscenariosDeMemoriaDeLaPestana, _EscenariosDeMemoriaQueSeVacia, _EscenariosDePrecargaDelMenu, _EscenariosDeEsqueletoP2, _EscenariosDeEsqueletoP5P6P7), strict=True)),
            **dict(zip(SPEC_020, (_EscenariosDeCifrasConSuUnidad, _EscenariosDeConstanciaYEnlaces, _EscenariosDeCoordinacion,
                                  _EscenariosDeDocumentosYGuardas, _EscenariosDeFranjaYHallazgos, _EscenariosDeLeyendas,
                                  _EscenariosDeNivelEnP3YConstancia, _EscenariosDeRespuestaDeLaMetaSinExcedente, _EscenariosDeSiglasYExport), strict=True)),
            **dict(zip(SPEC_021, (_EscenariosDeDescripcionDelPi, _EscenariosDeTablaSola, _EscenariosDePestanasPorPi,
                                  _EscenariosDeDocumentos021, _EscenariosDeColumnaCentrada,
                                  _EscenariosDeCifrasJuntoALaEscritura, _EscenariosDeBarraDelLogro), strict=True)),
            **dict(zip(SPEC_022, (_EscenariosDeR18CursoListo, _EscenariosDeAnalisisBase,
                                  _EscenariosDeAnalisisBorradorYDeclaracion, _EscenariosDeAnalisisVigencia,
                                  _EscenariosDeR18DescargaOficial, _EscenariosDeR18Plantilla,
                                  _EscenariosDeR18HojasOficiales, _EscenariosDeR18MarcasYConstancia,
                                  _EscenariosDeR18ResumenPorCategorias, _EscenariosDeP12EntradaYEstados,
                                  _EscenariosDeP12AyudaYAnalisis, _EscenariosDeHumoR18Oficial,
                                  _EscenariosDeR17RecuadroSig), strict=True)),
            **dict(zip(SPEC_023, (_EscenariosDeCasillaVacia, _EscenariosSinLaRegla, _EscenariosDeConsejoYAntesDeSubir,
                                  _EscenariosDeReglaYBase, _EscenariosDeAprobarReglas), strict=True)),
            **dict(zip(SPEC_024, (_EscenariosDeParametroSo024, _EscenariosDeSoEnElAvance024, _EscenariosDeR17PorSo024, _EscenariosDeRubricasDelSo024, _EscenariosDeZipPorSo024, _EscenariosDeZipPorSoR18024, _EscenariosDeR18PorSo024, _EscenariosDePantallaZipPorSoEnP7024, _EscenariosDeEnlaceR17PorSo024), strict=True)),
            **dict(zip(SPEC_025, (_EscenariosDeRuta4ConR17025, _EscenariosDeRuta2CursosQueCoordina025,
                                  _EscenariosDeTarjetaAhora025, _EscenariosDeOrdenDeLosPasos025, _EscenariosDeDespuesLeToca025,
                                  _EscenariosDeEstadoDeEspera025, _EscenariosDeEstadoDeFin025,
                                  _EscenariosDeMenuConMiSiguientePaso025, _EscenariosDeConteoDelMenu025,
                                  _EscenariosDeLlegadaPorCuenta025, _EscenariosDeCaminoDe4Pasos025,
                                  _EscenariosDeLineaDelPaso025, _EscenariosDeAntesDeDeclarar025,
                                  _EscenariosDeAvisoTrasDeclarar025, _EscenariosDeR18PasoAPaso025,
                                  _EscenariosDeRegistroDeDescargasR17025, _EscenariosDeRegistroDeDescargasR18025,
                                  _EscenariosDeLoDescargado025, _EscenariosDeFaltaDescargarlo025,
                                  _EscenariosDeLlegadaCoordinacionDelCurso025, _EscenariosDeTarjetaDeLaCarrera025,
                                  _EscenariosDeLaCarrera025, _EscenariosDeLlegadaDelDirector025,
                                  _EscenariosDeR18DesdeP13025, _EscenariosDeR18DesdeP7025,
                                  _EscenariosDeR18DeclaradoEnP12025), strict=True)),
            **dict(zip(SPEC_026, (_EscenariosDeRuta28DelProfesor026, _EscenariosDeIndicadoresDeLaRuta28026,
                                  _EscenariosDeMenuDelTableroPorCuenta026, _EscenariosDeResumenDelProfesor026,
                                  _EscenariosDeHistoricoDeUnaLinea026, _EscenariosDeCursoConVariosProfesores026,
                                  _EscenariosDeCursoConUnProfesor026, _EscenariosDeHistoricosEnGraficosPequenos026,
                                  _EscenariosDeCarreraPorCurso026, _EscenariosDeSoYSusIndicadores026,
                                  _EscenariosDeCarreraConUnCurso026, _EscenariosDeCompetenciasPorNivelDelCurso026,
                                  _EscenariosDeUnaMedidaUnaVez026, _EscenariosDeLeyendaDelEstado026,
                                  _EscenariosDeTitulosConLaConclusion026, _EscenariosDeCalificacionesYAlumnos026,
                                  _EscenariosDeUnSoloIndicador026, _EscenariosDeDescripcionDeSoYPi026,
                                  _EscenariosDeAccesibilidadDelTablero026,
                                  _EscenariosDeCursoElegidoDeLaCoordinacion026), strict=True)),
            **dict(zip(SPEC_027, (_EscenariosDeRuta32DeLosEvaluados027,
                                  _EscenariosDeQuienCuentaComoEvaluado027,
                                  _EscenariosDePlantillaDelCurso027,
                                  _EscenariosDeRuta33GuardarElAvance027,
                                  _EscenariosDeTrabajosEnLaRuta17027,
                                  _EscenariosDeTrabajosEnElAvance027,
                                  _EscenariosDeEntradaATrabajos027,
                                  _EscenariosDeArchivosSueltos027,
                                  _EscenariosDeZipDeBlackboard027,
                                  _EscenariosDeDeQuienEsCadaArchivo027,
                                  _EscenariosDeNumeroDeGrupo027,
                                  _EscenariosDeQuienFalta027,
                                  _EscenariosDeAvisosDeCoherencia027,
                                  _EscenariosDeIndiceCsv027,
                                  _EscenariosDePaqueteOrdenado027,
                                  _EscenariosDeRecuperarConElIndice027,
                                  _EscenariosDeTecladoYAvisos027,
                                  _EscenariosDeAvisoAntesDeSalir027,
                                  _EscenariosDeRubricaDeMedicion027), strict=True)),
            **dict(zip(SPEC_028, (_EscenariosDeCampanaEnLaCabecera028,
                                  _EscenariosDePanelConLosPasos028,
                                  _EscenariosDeEnviarRecordatorio028,
                                  _EscenariosDeRecibirRecordatorio028,
                                  _EscenariosDeRecordarDesdeP7028,
                                  _EscenariosDeFijarFechaLimite028,
                                  _EscenariosDeTonoPorFecha028,
                                  _EscenariosDePrivacidadDeLosAvisos028,
                                  _EscenariosDeLeerLaConversacion028,
                                  _EscenariosDeEnviarMensaje028,
                                  _EscenariosDePantallaMensajes028,
                                  _EscenariosDeConsultaPeriodica028,
                                  _EscenariosDeMensajesSinLeer028,
                                  _EscenariosDeCambioDePersonas028,
                                  _EscenariosDeConservacionDeMensajes028,
                                  _EscenariosDeHiloConLaCarrera028,
                                  _EscenariosDeEscribirEnElHiloConLaCarrera028,
                                  _EscenariosDePantallaDelHiloConLaCarrera028,
                                  _EscenariosDeSinLeerDelHiloConLaCarrera028,
                                  _EscenariosDeRelevoEnElHiloConLaCarrera028,
                                  _EscenariosDeReservaDelHiloConLaCarrera028), strict=True))}
_POR_ARCHIVO = pytest.mark.parametrize("ruta", list(_ARMADAS),
                                       ids=["carga", "r17_constancia", "exports_blackboard", "resultados",
                                            "alcance_y_privacidad", *HISTORIAS_DE_LA_SPEC_005, "programacion_docente", "secciones_sin_docente",
                                            "siguiente_paso", "antes_de_subir", "que_corregir", "rotulos_por_cuenta",
                                            "avance_del_registro", *HISTORIAS_DE_LA_SPEC_008, *HISTORIAS_DE_LA_SPEC_009,
                                            *HISTORIAS_DE_LA_SPEC_010, *HISTORIAS_DE_LA_SPEC_014,
                                            *HISTORIAS_DE_LA_SPEC_015, *HISTORIAS_DE_LA_SPEC_016,
                                            *HISTORIAS_DE_LA_SPEC_017, *HISTORIAS_DE_LA_SPEC_018,
                                            *HISTORIAS_DE_LA_SPEC_019,
                                            *HISTORIAS_DE_LA_SPEC_020,
                                            *(f"{nombre}_021" for nombre in HISTORIAS_DE_LA_SPEC_021),
                                            *(f"{nombre}_022" for nombre in HISTORIAS_DE_LA_SPEC_022),
                                            *(f"{nombre}_023" for nombre in HISTORIAS_DE_LA_SPEC_023),
                                            *(f"{nombre}_024" for nombre in HISTORIAS_DE_LA_SPEC_024),
                                            *(f"{nombre}_025" for nombre in HISTORIAS_DE_LA_SPEC_025),
                                            *(f"{nombre}_026" for nombre in HISTORIAS_DE_LA_SPEC_026),
                                            *(f"{nombre}_027" for nombre in HISTORIAS_DE_LA_SPEC_027),
                                            *(f"{nombre}_028" for nombre in HISTORIAS_DE_LA_SPEC_028)])
_ENCABEZADO = re.compile(r"^[ \t]*(Escenario|Esquema del escenario):[ \t]*(.+?)[ \t]*$", re.MULTILINE)
_CARACTERISTICA = re.compile(r"^[ \t]*Característica:[ \t]*(.+?)[ \t]*$", re.MULTILINE)
# Palabras de paso del español de Gherkin (gherkin-languages.json), sin el asterisco. Y, E y Pero
# toman el tipo del paso anterior.
_TIPO_DE = {"Dado": "given", "Dada": "given", "Dados": "given", "Dadas": "given", "Cuando": "when", "Entonces": "then"}
_CONTINUAN = ("Y", "E", "Pero")
_PASO = re.compile(r"^[ \t]*(Dado|Dada|Dados|Dadas|Cuando|Entonces|Y|E|Pero)[ \t]")


def _texto(ruta: str) -> str:
    return (RAIZ / ruta).read_text(encoding="utf-8")


def _encabezados(ruta: str) -> list[tuple[str, str]]:
    """Palabra clave y nombre de cada escenario, leídos del texto sin analizador de Gherkin."""
    return _ENCABEZADO.findall(_texto(ruta))


def _titulo(ruta: str) -> str:
    """Nombre de la Característica, leído del texto."""
    [titulo] = _CARACTERISTICA.findall(_texto(ruta))
    return titulo


def _pasos_de_antecedentes(ruta: str) -> list[tuple[str, str | None]]:
    """Palabra clave y tipo de cada paso de Antecedentes, leídos del texto."""
    pasos: list[tuple[str, str | None]] = []
    dentro, anterior = False, None
    for linea in _texto(ruta).splitlines():
        limpia = linea.strip()
        if limpia.startswith("Antecedentes:"):
            dentro = True
        elif dentro and (limpia.startswith(("@", "Regla:")) or _ENCABEZADO.match(linea)):
            break
        elif dentro and (paso := _PASO.match(linea)):
            palabra = paso.group(1)
            anterior = _TIPO_DE.get(palabra, anterior)
            pasos.append((palabra, anterior))
    return pasos


def _tablas_de_ejemplos(ruta: str) -> dict[str, list[tuple[str, int]]]:
    """Nombre y filas de datos de cada tabla de Ejemplos, por esquema, leídos del texto."""
    tablas: dict[str, list[list]] = {}
    esquema, en_tabla, con_encabezado = None, False, False
    for linea in _texto(ruta).splitlines():
        limpia = linea.strip()
        if encabezado := _ENCABEZADO.match(linea):
            palabra, nombre = encabezado.groups()
            esquema = nombre if palabra == "Esquema del escenario" else None
            if esquema is not None:
                tablas[esquema] = []
            en_tabla = False
        elif esquema is not None and limpia.startswith("Ejemplos:"):
            tablas[esquema].append([limpia.removeprefix("Ejemplos:").strip(), 0])
            en_tabla, con_encabezado = True, False
        elif en_tabla and limpia.startswith("|"):
            if con_encabezado:
                tablas[esquema][-1][1] += 1
            con_encabezado = True
        elif en_tabla and limpia and not limpia.startswith("#"):
            en_tabla = False
    return {nombre: [(tabla, filas) for tabla, filas in lista] for nombre, lista in tablas.items()}


def _filas_de_ejemplos(ruta: str) -> int:
    """Filas de datos de las tablas de Ejemplos, sin contar la fila de encabezado de cada tabla."""
    filas, en_tabla, con_encabezado = 0, False, False
    for linea in _texto(ruta).splitlines():
        limpia = linea.strip()
        if limpia.startswith("Ejemplos:"):
            en_tabla, con_encabezado = True, False
        elif en_tabla and limpia.startswith("|"):
            filas += 1 if con_encabezado else 0
            con_encabezado = True
        elif en_tabla and limpia and not limpia.startswith("#"):
            en_tabla = False
    return filas


def _feature(ruta: str) -> Feature:
    [feature] = get_features([str(RAIZ / ruta)])
    return feature


@_POR_ARCHIVO
def test_scenarios_arma_una_funcion_por_escenario_desde_specs(ruta: str) -> None:
    funciones = [f for nombre, f in vars(_ARMADAS[ruta]).items() if nombre.startswith("test_")]
    plantillas = [scenario_wrapper_template_registry[f] for f in funciones]
    encabezados = _encabezados(ruta)

    assert len(encabezados) > 0
    assert len(funciones) == len(encabezados)
    assert sorted(p.name for p in plantillas) == sorted(nombre for _, nombre in encabezados)
    # La ruta relativa se resuelve desde la raíz (bdd_features_base_dir = "."), sin copias en tests/.
    assert {Path(p.feature.filename) for p in plantillas} == {RAIZ / ruta}
    assert not list((RAIZ / "tests").rglob("*.feature"))


@_POR_ARCHIVO
def test_cada_esquema_trae_todas_las_filas_de_sus_ejemplos(ruta: str) -> None:
    feature = _feature(ruta)
    esquemas = [e for e in feature.scenarios.values() if e.templated]
    lineas = _texto(ruta).splitlines()

    assert len(esquemas) == sum(1 for palabra, _ in _encabezados(ruta) if palabra == "Esquema del escenario")
    assert sum(len(t.examples) for e in esquemas for t in e.examples) == _filas_de_ejemplos(ruta)
    # Cada esquema trae las mismas tablas que el texto, con su nombre (vacío en «Ejemplos:» sin nombre)
    # y su número de filas.
    leidas = {e.name: [(t.name or "", len(t.examples)) for t in e.examples] for e in esquemas}
    assert leidas == _tablas_de_ejemplos(ruta)
    for esquema in esquemas:
        assert esquema.examples, esquema.name
        texto_de_pasos = " ".join(paso.name for paso in esquema.steps)
        for tabla in esquema.examples:
            assert lineas[tabla.line_number - 1].strip().startswith("Ejemplos:")
            assert tabla.examples, f"{esquema.name}: una tabla de Ejemplos sin filas"
            for parametro in tabla.example_params:
                # Cambio del 2026-11-25 (T014 de la spec 010). Una columna «caso» sin uso en los pasos es el rótulo de la
                # fila, como en los Ejemplos de nombre_en_la_base.feature, y no un parámetro olvidado.
                if parametro == "caso" and f"<{parametro}>" not in texto_de_pasos:
                    continue
                assert f"<{parametro}>" in texto_de_pasos, f"{esquema.name}: <{parametro}> no aparece en los pasos"
    for escenario in feature.scenarios.values():
        if not escenario.templated:
            assert not escenario.examples, escenario.name


@_POR_ARCHIVO
def test_la_caracteristica_y_sus_antecedentes_se_leen_como_en_el_texto(ruta: str) -> None:
    feature = _feature(ruta)
    pasos = _pasos_de_antecedentes(ruta)

    assert feature.keyword == "Característica"
    assert feature.name == _titulo(ruta)
    if ruta in SIN_ANTECEDENTES:
        assert feature.background is None and not pasos
        assert "Antecedentes:" not in [linea.strip() for linea in _texto(ruta).splitlines()]
        return
    assert feature.background is not None and pasos
    assert _texto(ruta).splitlines()[feature.background.line_number - 1].strip() == "Antecedentes:"
    assert [(p.keyword.strip(), p.type) for p in feature.background.steps] == pasos


def test_el_analizador_reconoce_las_palabras_clave_en_espanol() -> None:
    feature = _feature(CARGA)

    assert feature.language == "es"
    assert {e.keyword for e in feature.scenarios.values()} == {"Escenario", "Esquema del escenario"}

    palabras = {p.keyword.strip() for e in feature.scenarios.values() for p in e.steps}
    assert {"Dado", "Cuando", "Entonces", "Y", "Pero"} <= palabras


def test_cada_paso_toma_el_tipo_de_su_palabra_clave() -> None:
    feature = _feature(CARGA)
    for escenario in feature.scenarios.values():
        anterior = None
        for paso in escenario.steps:
            palabra = paso.keyword.strip()
            if palabra in _CONTINUAN:
                assert anterior is not None, f"{escenario.name}: «{palabra}» abre la lista de pasos"
                assert paso.type == anterior, f"{escenario.name}: «{palabra} {paso.name}»"
            else:
                assert paso.type == _TIPO_DE[palabra], f"{escenario.name}: «{palabra} {paso.name}»"
            anterior = paso.type
    assert [p for e in feature.scenarios.values() for p in e.steps if p.keyword.strip() == "Pero"]


@_POR_ARCHIVO
def test_ningun_escenario_queda_vacio(ruta: str) -> None:
    for escenario in _feature(ruta).scenarios.values():
        propios = [p for p in escenario.steps if p.background is None]
        assert propios, f"{escenario.name}: sin pasos"
        assert any(p.type == "then" for p in propios), f"{escenario.name}: sin un Entonces que compruebe algo"


@_POR_ARCHIVO
def test_cada_escenario_lleva_su_historia_y_su_corte(ruta: str) -> None:
    # Constitución, principio V. Cada escenario lleva @US-NN y @corte1 o @corte2. Cambio del 2026-12-05 (T010 de la spec
    # 014). Las historias llegan a tres dígitos desde US-100, como en la rama de la spec 013.
    for escenario in _feature(ruta).scenarios.values():
        historias = [t for t in escenario.tags if re.fullmatch(r"US-\d{2,3}", t)]
        cortes = [t for t in escenario.tags if t in ("corte1", "corte2", "corte4")]
        # Cambio del 2026-12-08 (T010 de la spec 017). El barrido de datos inventados (SC-033) es una tarea sin historia,
        # como T041, y su escenario lleva @SC-033 sin @US-NN.
        assert len(historias) == (0 if escenario.name in SIN_HISTORIA else 1), f"{escenario.name}: {sorted(escenario.tags)}"
        assert len(cortes) == 1, f"{escenario.name}: {sorted(escenario.tags)}"


@pytest.mark.parametrize("ruta", [RESULTADOS, ALCANCE], ids=["resultados", "alcance_y_privacidad"])
def test_cada_escenario_de_la_spec_004_lleva_su_etiqueta_y_la_pantalla_va_a_vitest(ruta: str) -> None:
    # spec.md de la spec 004. Cada escenario lleva @spec004, y uno que abre o nombra la pantalla P6 lleva además
    # @delegado_a_vitest, porque lo prueba Vitest en el Front y no pytest-bdd.
    for escenario in _feature(ruta).scenarios.values():
        assert "spec004" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
        pantalla = escenario.name.startswith("P6 ") or any("P6" in paso.name for paso in escenario.steps)
        assert pantalla == ("delegado_a_vitest" in escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"


def test_la_spec_005_trae_86_escenarios_con_119_casos_y_24_van_a_vitest() -> None:
    # T003 y T012 de specs/005-oportunidades-de-mejora/tasks.md, con los cuatro .feature definitivos del 2026-11-24 y el
    # escenario «P4 avisa que hay cambios sin declarar» del 2026-12-07.
    # Cada escenario lleva @spec005, @corte1 y una sola historia de las que spec.md asigna a su archivo. Un escenario
    # que nombra una pantalla, de P1 a P7, lleva @delegado_a_vitest y ninguno más, porque lo prueba Vitest en el Front.
    # Los Antecedentes de los tres archivos con base piden V1_15, la migración de la spec (FR-004 de la spec 008).
    escenarios, casos, delegados, historias = 0, 0, 0, set()
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_005, SPEC_005, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_005[nombre]}
        feature = _feature(ruta)
        for escenario in feature.scenarios.values():
            escenarios += 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec005", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{2}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            pantalla = bool(_PANTALLA.search(escenario.name)) or any(_PANTALLA.search(p.name) for p in escenario.steps)
            assert pantalla == ("delegado_a_vitest" in escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            delegados += pantalla
        if nombre != "navegacion":
            [base] = [p.name for p in feature.background.steps if p.name.startswith("una base PostgreSQL 18")]
            assert "con las migraciones V1_01 a V1_15" in base, f"{nombre}: {base}"
        assert "V1_12" not in " ".join(e.name for e in feature.scenarios.values()), nombre
    assert (escenarios, casos, delegados) == (86, 119, 24)
    assert historias == {f"US-{n}" for n in range(45, 55)}


def _titulos_enlazados() -> set[str]:
    """Títulos que algún módulo de pasos enlaza con @scenario(FEATURE, «título»), leídos del código sin importarlo."""
    titulos = set()
    for modulo in (RAIZ / "tests" / "aceptacion" / "pasos").glob("test_*.py"):
        for nodo in ast.walk(ast.parse(modulo.read_text(encoding="utf-8"))):
            if (isinstance(nodo, ast.Call) and getattr(nodo.func, "id", None) == "scenario" and len(nodo.args) >= 2
                    and isinstance(nodo.args[1], ast.Constant)):
                titulos.add(nodo.args[1].value)
    return titulos


def test_cada_escenario_de_la_spec_005_sin_vitest_tiene_su_paso_de_pytest_bdd() -> None:
    # T038 de specs/005-oportunidades-de-mejora/tasks.md. Un escenario sin @delegado_a_vitest que ningún módulo enlaza
    # con @scenario no corre en ninguna parte, así que esta prueba lo nombra antes de que quede sin probar.
    enlazados = _titulos_enlazados()
    sin_enlace = [f"{ruta.rsplit('/', 1)[1]}: {escenario.name}" for ruta in SPEC_005
                  for escenario in _feature(ruta).scenarios.values()
                  if "delegado_a_vitest" not in escenario.tags and escenario.name not in enlazados]
    assert sin_enlace == []


def test_la_spec_006_trae_20_escenarios_con_30_casos_y_ninguno_va_a_vitest() -> None:
    # T003 y T011 de specs/006-programacion-docente/tasks.md. Cada escenario lleva @spec006, y ninguno lleva
    # @delegado_a_vitest, porque la spec no cambia ninguna pantalla.
    escenarios = casos = 0
    for ruta in (PROGRAMACION, SIN_DOCENTE):
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec006", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            assert "delegado_a_vitest" not in escenario.tags, escenario.name
    assert (escenarios, casos) == (20, 30)


_PANTALLA = re.compile(r"\bP[1-7]\b")
_ETAPAS = ("etapa_a", "etapa_b")


def _casos_por_etapa(escenario: Any) -> list[tuple[str, list[str]]]:
    """Etapa y pasos de cada caso del escenario, con los Antecedentes, y cada fila de Ejemplos ya escrita en ellos."""
    propias = [t for t in escenario.tags if t in _ETAPAS]
    if not escenario.templated:
        [etapa] = propias
        return [(etapa, [paso.name for paso in escenario.steps])]
    casos = []
    for tabla in escenario.examples:
        [etapa] = propias or [t for t in tabla.tags if t in _ETAPAS]
        casos += [(etapa, [paso.name for paso in escenario.render(fila).steps]) for fila in tabla.as_contexts()]
    return casos


def test_la_spec_007_trae_35_escenarios_con_72_casos_y_29_van_a_vitest() -> None:
    # T003 y T013 de specs/007-experiencia-por-cuenta/tasks.md. Cada escenario lleva @spec007 y @corte1, y una sola
    # etapa, en el escenario o, si no la lleva, en cada bloque de Ejemplos, como el esquema del menú de US-63, cuya
    # fila de P7 es de la etapa B. Un escenario que nombra una pantalla, de P1 a P7, lleva @delegado_a_vitest y
    # ninguno más, y en la etapa A el Back prueba solo el esquema del lector de US-60 (FR-001).
    escenarios, casos, delegados = 0, {"etapa_a": 0, "etapa_b": 0}, 0
    del_back_en_la_etapa_a = []
    for ruta in SPEC_007:
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            assert {"spec007", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            assert len([t for t in escenario.tags if t in _ETAPAS]) <= 1, f"{escenario.name}: {sorted(escenario.tags)}"
            de_cada_caso = _casos_por_etapa(escenario)
            for etapa, _ in de_cada_caso:
                casos[etapa] += 1
            pantalla = any(_PANTALLA.search(paso) for _, pasos in de_cada_caso for paso in pasos)
            assert pantalla == ("delegado_a_vitest" in escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            delegados += pantalla
            if not pantalla and any(etapa == "etapa_a" for etapa, _ in de_cada_caso):
                del_back_en_la_etapa_a.append((ruta, escenario.name))
    assert (escenarios, sum(casos.values())) == (35, 72)
    assert casos == {"etapa_a": 50, "etapa_b": 22}
    assert delegados == 29
    assert del_back_en_la_etapa_a == [
        (ANTES_DE_SUBIR, "El lector de exports reconoce el nombre que propone P3 y no el que lleva guiones")]


def test_la_spec_008_trae_207_escenarios_con_266_casos_41_van_a_vitest_y_14_a_playwright() -> None:
    # T003 y T013 de specs/008-ciclo-quimica-industrial/tasks.md. Cada escenario lleva @spec008, @corte1 y una sola
    # historia de las que spec.md asigna a su archivo, y ninguno va a la vez a Vitest y a Playwright. Las 24 historias,
    # de US-67 a US-90, tienen al menos un escenario.
    escenarios, casos, delegados, del_navegador, historias = 0, 0, 0, 0, set()
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_008, SPEC_008, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_008[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec008", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{2}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert not (a_vitest and a_playwright), f"{escenario.name}: {sorted(escenario.tags)}"
            delegados += a_vitest
            del_navegador += a_playwright
    # 258 casos desde el cambio del 2026-11-23 del cierre, que suma al esquema de US-83 la fila 43 del R-17 cambiada. Desde
    # la enmienda J-192 de la spec 022 (2026-12-15) son 207 escenarios con 266 casos, porque alcance_coordinacion.feature suma
    # tres escenarios de US-70 con cinco casos y dos de US-72 con tres casos.
    assert (escenarios, casos) == (207, 266)
    assert (delegados, del_navegador) == (41, 14)
    assert historias == {f"US-{n}" for n in range(67, 91)}


def test_la_spec_009_trae_17_escenarios_con_17_casos_1_va_a_vitest_y_ninguno_a_playwright() -> None:
    # T003 y T014 de specs/009-resumen-del-curso/tasks.md. Cada escenario lleva @spec009, @corte1 y una sola historia de
    # las que spec.md asigna a su archivo, y ninguno va a la vez a Vitest y a Playwright. Ningún escenario es un esquema,
    # así que los casos son los escenarios. Las cuatro historias, de US-91 a US-94, tienen al menos un escenario, y el de
    # pantalla de US-92 es el único que no corre el Back. El 2026-12-09 la spec 011 retiró los otros seis de P8 (US-180 y
    # US-181 los reemplazan), así que quedan 17 escenarios y no 23.
    escenarios, casos, delegados, del_navegador, historias = 0, 0, 0, 0, set()
    por_archivo: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_009, SPEC_009, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_009[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec009", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{2}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert not (a_vitest and a_playwright), f"{escenario.name}: {sorted(escenario.tags)}"
            # Solo los escenarios de pantalla, que nombran P8, van al Front.
            assert (a_vitest or a_playwright) == (nombre == "pantalla_resumen_del_curso"), escenario.name
            delegados += a_vitest
            del_navegador += a_playwright
    assert (escenarios, casos) == (17, 17)
    assert por_archivo == {"resumen_del_curso": 14, "pantalla_resumen_del_curso": 1, "conciliacion_del_curso": 2}
    assert (delegados, del_navegador) == (1, 0)
    assert historias == {f"US-{n}" for n in range(91, 95)}


def test_cada_escenario_de_la_spec_009_sin_vitest_ni_playwright_tiene_su_paso_de_pytest_bdd() -> None:
    # Un escenario del Back que ningún módulo enlaza con @scenario no corre en ninguna parte, así que esta prueba lo
    # nombra antes de que quede sin probar. Los 16 escenarios de resumen_del_curso.feature y conciliacion_del_curso.feature
    # los atan test_resumen_del_curso_feature.py y test_conciliacion_del_curso_feature.py (T021 a T023).
    enlazados = _titulos_enlazados()
    sin_enlace = [f"{ruta.rsplit('/', 1)[1]}: {escenario.name}" for ruta in SPEC_009
                  for escenario in _feature(ruta).scenarios.values()
                  if not {"delegado_a_vitest", "playwright"} & set(escenario.tags) and escenario.name not in enlazados]
    assert sin_enlace == []


def test_la_spec_010_trae_30_escenarios_con_42_casos_y_ninguno_va_a_vitest_ni_a_playwright() -> None:
    # T003 y T014 de specs/010-nombre-del-profesor/tasks.md. Cada escenario lleva @spec010, @corte1 y una sola historia
    # de las que spec.md asigna a su archivo, y ninguno lleva @delegado_a_vitest ni @playwright, porque la spec no
    # cambia ninguna pantalla ni ruta (AD-76). Las cinco historias, de US-95 a US-99, tienen al menos un escenario, y
    # los Antecedentes de los cuatro archivos piden la base de la spec 010 con V1_16.
    escenarios, casos, historias = 0, 0, set()
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_010, SPEC_010, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_010[nombre]}
        feature = _feature(ruta)
        for escenario in feature.scenarios.values():
            escenarios += 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec010", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{2}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            assert not {"delegado_a_vitest", "playwright"} & set(escenario.tags), escenario.name
        pasos = " ".join(paso.name for paso in feature.background.steps)
        assert "V1_16" in pasos or "spec 010" in pasos, f"{nombre}: {pasos}"
    assert (escenarios, casos) == (30, 42)
    assert historias == {f"US-{n}" for n in range(95, 100)}


def test_la_spec_014_trae_29_escenarios_con_40_casos_21_van_a_vitest_y_8_a_playwright() -> None:
    # T010 de specs/014-identidad-visual-ulima/tasks.md. Cada escenario lleva @spec014, @corte1 y una sola historia de las
    # que spec.md asigna a su archivo, y va a Vitest o a Playwright, nunca a los dos ni al Back, porque la spec solo
    # cambia el Front. Las cinco historias, de US-119 a US-123, tienen al menos un escenario. Desde el 2026-12-09 la spec 011
    # retira «La línea de la meta se ve sobre cualquier tramo de la barra de P8», porque P8 ya no dibuja esa barra. Desde la
    # enmienda del 2026-12-10, encabezado_ulima.feature quita la fila de Ingreso y tarjeta_de_ingreso.feature suma US-288, con 7
    # escenarios de Vitest y un esquema de Playwright de 2 casos. La enmienda del 2026-12-11 (J-184) suma a encabezado_ulima.feature el
    # escenario de Vitest del ícono de la pestaña.
    escenarios, casos, delegados, del_navegador, historias = 0, 0, 0, 0, set()
    por_archivo: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_014, SPEC_014, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_014[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec014", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert a_vitest != a_playwright, f"{escenario.name}: {sorted(escenario.tags)}"
            delegados += a_vitest
            del_navegador += a_playwright
    assert (escenarios, casos) == (29, 40)
    assert por_archivo == {"identidad_visual": 10, "encabezado_ulima": 6, "pantallas_ulima": 5, "tarjeta_de_ingreso": 8}
    assert (delegados, del_navegador) == (21, 8)
    assert historias == {f"US-{n}" for n in range(119, 124)} | {"US-288"}


def test_la_spec_015_trae_24_escenarios_con_37_casos_13_van_a_pytest_bdd_11_a_vitest_y_ninguno_a_playwright() -> None:
    # T010 de specs/015-alumnos-para-la-meta/tasks.md. Cada escenario lleva @spec015, @corte1 y una sola historia de las
    # que spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a Playwright, nunca a dos. Los nueve escenarios de
    # US-124 y los cuatro de la cabecera de la ruta 13 de US-126 van a pytest-bdd, y los que abren P4 o P6 van al Front.
    # Las cinco historias, de US-124 a US-128, tienen al menos un escenario. Cambio del 2026-12-10 (spec 021). Salen las tarjetas
    # de P4: respuesta_de_la_meta.feature conserva solo el orden de la sección, US-128 se retira con sus escenarios y
    # alumnos_que_no_cuentan.feature pierde el de la tarjeta de los alumnos sin evidencia. Antes eran 41 escenarios con 61
    # casos, 26 a Vitest y 2 a Playwright.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    del_back: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_015, SPEC_015, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_015[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec015", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert not (a_vitest and a_playwright), f"{escenario.name}: {sorted(escenario.tags)}"
            destino = "vitest" if a_vitest else "playwright" if a_playwright else "pytest-bdd"
            destinos[destino] += 1
            if destino == "pytest-bdd":
                del_back[nombre] = del_back.get(nombre, 0) + 1
    assert (escenarios, casos) == (24, 37)
    assert por_archivo == {"alumnos_para_la_meta": 9, "respuesta_de_la_meta": 1, "alumnos_que_no_cuentan": 9,
                           "meta_en_mis_logros": 5}
    assert destinos == {"pytest-bdd": 13, "vitest": 11, "playwright": 0}
    assert del_back == {"alumnos_para_la_meta": 9, "alumnos_que_no_cuentan": 4}
    assert historias == {f"US-{n}" for n in range(124, 128)}


def test_la_spec_016_trae_44_escenarios_con_50_casos_39_van_a_pytest_bdd_2_a_vitest_y_3_a_playwright() -> None:
    # T010 de specs/016-r18-y-doble-rol/tasks.md. Cada escenario lleva @spec016, @corte1 y una sola historia de las
    # que spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a Playwright, nunca a dos. Los escenarios que
    # abren P2 o P8 van a Vitest, el humo con la cuenta del Director va a Playwright y el resto corre en el Back. Las
    # catorce historias, de US-129 a US-142, tenían al menos un escenario. Cambio del 2026-12-10 (spec 022, T314). La spec 022 retira
    # seis escenarios de r18_descarga.feature, los catorce de r18_hojas.feature y los cinco de r18_en_p8.feature, así que quedan 44
    # escenarios con 50 casos, 39 en pytest-bdd, 2 en Vitest y 3 en Playwright, y US-130, US-131, US-132 y US-142 quedan sin
    # escenario. Antes eran 69 escenarios con 80 casos, 59 en pytest-bdd, 7 en Vitest y 3 en Playwright.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    del_back: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_016, SPEC_016, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_016[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec016", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert not (a_vitest and a_playwright), f"{escenario.name}: {sorted(escenario.tags)}"
            destino = "vitest" if a_vitest else "playwright" if a_playwright else "pytest-bdd"
            destinos[destino] += 1
            if destino == "pytest-bdd":
                del_back[nombre] = del_back.get(nombre, 0) + 1
    assert (escenarios, casos) == (44, 50)
    assert por_archivo == {"r18_descarga": 2, "coordinacion_que_dicta": 16, "subir_desde_p2": 4,
                           "puesta_en_marcha_ambiental": 19, "humo_con_la_cuenta_del_director": 3}
    assert destinos == {"pytest-bdd": 39, "vitest": 2, "playwright": 3}
    assert del_back == {"r18_descarga": 2, "coordinacion_que_dicta": 16, "subir_desde_p2": 2, "puesta_en_marcha_ambiental": 19}
    assert historias == {f"US-{n}" for n in range(129, 143)} - {"US-130", "US-131", "US-132", "US-142"}


def test_cada_escenario_de_la_spec_016_sin_vitest_ni_playwright_tiene_su_paso_de_pytest_bdd() -> None:
    # T039 de specs/016-r18-y-doble-rol/tasks.md. Un escenario del Back que ningún módulo enlaza con @scenario no corre en
    # ninguna parte, así que esta prueba lo nombra antes de que quede sin probar. Los 39 escenarios del Back los atan
    # test_r18_feature.py (el 403 y los 422), test_coordinacion_que_dicta_feature.py, test_puesta_en_marcha_ambiental_feature.py y los módulos
    # de la ruta 4 y de la sesión.
    enlazados = _titulos_enlazados()
    sin_enlace = [f"{ruta.rsplit('/', 1)[1]}: {escenario.name}" for ruta in SPEC_016
                  for escenario in _feature(ruta).scenarios.values()
                  if not {"delegado_a_vitest", "playwright"} & set(escenario.tags) and escenario.name not in enlazados]
    assert sin_enlace == []


def test_la_spec_017_trae_74_escenarios_con_86_casos_50_van_a_pytest_bdd_18_a_vitest_y_6_a_playwright() -> None:
    # T010 de specs/017-clasificacion-y-sintesis/tasks.md. Cada escenario lleva @spec017, su corte (@corte1 en las P1 y
    # @corte2 en las P2) y una sola historia de las que spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a
    # Playwright, nunca a dos. Las pantallas P4 y las guías van al Front, y los humos van a Playwright. Las catorce
    # historias, de US-143 a US-156, tenían al menos un escenario. Cambio del 2026-12-10 (spec 022, T314). La spec 022 retira los 32
    # escenarios de r18_acciones_con_categorias.feature, r18_sintesis_bloque.feature y r18_sintesis_conteos.feature, así que quedan 74
    # escenarios con 86 casos, 50 en pytest-bdd, 18 en Vitest y 6 en Playwright, y US-151 a US-154 quedan sin escenario. Antes eran
    # 106 escenarios con 118 casos y 82 en pytest-bdd.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    del_back: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_017, SPEC_017, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_017[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert "spec017" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
            assert len({"corte1", "corte2"} & set(escenario.tags)) == 1, f"{escenario.name}: {sorted(escenario.tags)}"
            lleva = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            if escenario.name in SIN_HISTORIA:
                assert lleva == [] and "SC-033" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
            else:
                [historia] = lleva
                assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
                historias.add(historia)
            a_vitest, a_playwright = "delegado_a_vitest" in escenario.tags, "playwright" in escenario.tags
            assert not (a_vitest and a_playwright), f"{escenario.name}: {sorted(escenario.tags)}"
            destino = "vitest" if a_vitest else "playwright" if a_playwright else "pytest-bdd"
            destinos[destino] += 1
            if destino == "pytest-bdd":
                del_back[nombre] = del_back.get(nombre, 0) + 1
    assert (escenarios, casos) == (74, 86)
    assert por_archivo == {"base_y_catalogo": 13, "borrador_clasificado": 16, "declarar_clasificado": 15,
                           "p4_clasifica": 16, "guias_docentes": 4, "controles_y_privacidad": 6, "humo_clasificacion": 4}
    assert destinos == {"pytest-bdd": 50, "vitest": 18, "playwright": 6}
    assert del_back == {"base_y_catalogo": 13, "borrador_clasificado": 16, "declarar_clasificado": 15,
                        "controles_y_privacidad": 6}
    assert historias == {f"US-{n}" for n in range(143, 157)} - {"US-151", "US-152", "US-153", "US-154"}


def test_cada_escenario_p1_de_la_spec_017_del_back_tiene_su_paso_de_pytest_bdd() -> None:
    # T010 de specs/017-clasificacion-y-sintesis/tasks.md. Un escenario del Back que ningún módulo enlaza con @scenario no
    # corre en ninguna parte, así que esta prueba lo nombra antes de que quede sin probar. Los 44 escenarios P1 del Back
    # (@corte1, sin @delegado_a_vitest ni @playwright) los ata test_clasificacion_feature.py.
    enlazados = _titulos_enlazados()
    p1 = [(ruta, e) for ruta in SPEC_017 for e in _feature(ruta).scenarios.values()
          if "corte1" in e.tags and not {"delegado_a_vitest", "playwright"} & set(e.tags)]
    assert len(p1) == 44
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in p1 if e.name not in enlazados] == []


def test_cada_escenario_p2_de_la_spec_017_del_back_tiene_su_paso_de_pytest_bdd() -> None:
    # T042 de specs/017-clasificacion-y-sintesis/tasks.md. Los 38 escenarios P2 del Back (@corte2, sin @delegado_a_vitest
    # ni @playwright) los ataban test_r18_feature.py, test_sintesis_por_pi_feature.py y test_controles_017_feature.py. Cambio del
    # 2026-12-10 (spec 022, T314). Quedan 6, los de controles_y_privacidad.feature, que ata test_controles_017_feature.py. Un
    # título repetido en otro archivo podría tapar un escenario sin paso, así que cada título P2 aparece una sola vez.
    enlazados = _titulos_enlazados()
    p2 = [(ruta, e) for ruta in SPEC_017 for e in _feature(ruta).scenarios.values()
          if "corte2" in e.tags and not {"delegado_a_vitest", "playwright"} & set(e.tags)]
    assert len(p2) == 6
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_017 for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in p2 if e.name in otros] == []
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in p2 if e.name not in enlazados] == []


def _destino_de_la_018(escenario: Any) -> str:
    """Dónde corre un escenario de la 018: pytest-bdd, Vitest (@delegado_a_vitest), Playwright o a mano en el Windows."""
    marcas = [t for t in ("delegado_a_vitest", "playwright", "manual_windows") if t in escenario.tags]
    assert len(marcas) <= 1, f"{escenario.name}: {sorted(escenario.tags)}"
    return {"delegado_a_vitest": "vitest", "playwright": "playwright", "manual_windows": "manual_windows"}.get(
        marcas[0] if marcas else "", "pytest-bdd")


def test_la_spec_018_trae_198_escenarios_con_266_casos_y_cada_uno_lleva_su_historia_su_corte_y_su_destino() -> None:
    # T010 de specs/018-activacion-por-enlace/tasks.md. Cada escenario lleva @spec018, @SC-NNN, su corte (@corte1 en las P1 y
    # @corte2 en las P2) y una sola historia de las que spec.md asigna a su archivo, y va a pytest-bdd, a Vitest, a
    # Playwright o a mano en el Windows, nunca a dos. La pantalla P11 y el ingreso van al Front, los humos a Playwright y
    # lo que pide el Windows de Jefferson (@manual_windows) a mano. Las dieciocho historias, de US-157 a US-174, tienen al
    # menos un escenario.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0, "manual_windows": 0}
    casos_por_destino = dict.fromkeys(destinos, 0)
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_018, SPEC_018, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_018[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            propios = sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            casos += propios
            assert "spec018" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
            assert len({"corte1", "corte2"} & set(escenario.tags)) == 1, f"{escenario.name}: {sorted(escenario.tags)}"
            assert any(re.fullmatch(r"SC-\d{3}", t) for t in escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            destino = _destino_de_la_018(escenario)
            destinos[destino] += 1
            casos_por_destino[destino] += propios
    # Cambio del 2026-12-09, tras la revisión de otro proveedor. reenvio.feature suma el escenario de la activación que
    # termina mientras corre el reenvío, así que pasan a 198 escenarios y 266 casos, y a 161 y 225 los de pytest-bdd.
    assert (escenarios, casos) == (198, 266), (escenarios, casos)
    assert por_archivo == {"activar_y_entrar": 23, "archivos_de_enlaces": 14, "asignar_claves_de_prueba": 7,
                           "base_enlace": 29, "enlace_que_no_sirve": 12, "entorno_y_ramas": 10, "generar_enlaces": 14,
                           "humo_activacion": 9, "ingreso_orienta": 6, "migracion_y_publicacion": 9,
                           "pantalla_activar": 12, "privilegios_y_controles": 24, "reemplazo": 8, "reenvio": 10,
                           "rutas_publicas": 11}
    assert destinos == {"pytest-bdd": 161, "vitest": 25, "playwright": 8, "manual_windows": 4}, destinos
    assert casos_por_destino == {"pytest-bdd": 225, "vitest": 29, "playwright": 8, "manual_windows": 4}, casos_por_destino
    assert historias == {f"US-{n}" for n in range(157, 175)}


def test_cada_escenario_de_pytest_bdd_de_la_base_y_las_rutas_de_la_spec_018_tiene_su_paso() -> None:
    # T010, T020 a T023 y T030 a T033 de specs/018-activacion-por-enlace/tasks.md. Un escenario del Back que ningún módulo
    # enlaza con @scenario no corre en ninguna parte, así que esta prueba lo nombra antes de que quede sin probar. Los 102
    # escenarios de base_enlace, privilegios_y_controles, rutas_publicas, activar_y_entrar, enlace_que_no_sirve, reemplazo y
    # migracion_y_publicacion que no llevan @delegado_a_vitest, @playwright ni @manual_windows los atan sus módulos de
    # tests/aceptacion/pasos/. Un título repetido en un archivo de otra spec podría tapar un escenario sin paso, así que
    # cada título aparece solo en su archivo.
    propios = ("base_enlace", "privilegios_y_controles", "rutas_publicas", "activar_y_entrar", "enlace_que_no_sirve",
               "reemplazo", "migracion_y_publicacion")
    enlazados = _titulos_enlazados()
    rutas = [f"{SPEC_018_DIR}/{nombre}.feature" for nombre in propios]
    del_back = [(ruta, e) for ruta in rutas for e in _feature(ruta).scenarios.values()
                if _destino_de_la_018(e) == "pytest-bdd"]
    assert len(del_back) == 102
    otros = {e.name for ruta in _ARMADAS if ruta not in rutas for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in del_back if e.name in otros] == []
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_cada_escenario_de_pytest_bdd_de_los_quince_archivos_de_la_spec_018_tiene_su_paso() -> None:
    # Cierre de la spec 018 (2026-12-09). La prueba anterior cubre los siete archivos de la base y las rutas; esta cubre los
    # quince, porque los cuatro escenarios del Back de ingreso_orienta.feature quedaron sin módulo de pasos hasta que la
    # tabla de audit.md los mostró sin prueba. Los 161 escenarios sin @delegado_a_vitest, @playwright ni @manual_windows
    # los atan sus módulos de tests/aceptacion/pasos/, y ningún título se repite en el archivo de otra spec.
    enlazados = _titulos_enlazados()
    del_back = [(ruta, e) for ruta in SPEC_018 for e in _feature(ruta).scenarios.values()
                if _destino_de_la_018(e) == "pytest-bdd"]
    assert len(del_back) == 161
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_018 for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in del_back if e.name in otros] == []
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_la_spec_019_trae_61_escenarios_con_84_casos_y_todos_van_a_vitest() -> None:
    # T110 de specs/019-precarga-visual/tasks.md. Cada escenario lleva @spec019, un corte, un SC-NNN, una sola historia de
    # las que spec.md asigna a su archivo y @delegado_a_vitest, porque la spec solo cambia el Front: ninguno va a pytest-bdd.
    # Las siete historias, de US-190 a US-196, tienen al menos un escenario.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_019, SPEC_019, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_019[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            casos += sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            assert {"spec019", "delegado_a_vitest"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            assert len({"corte1", "corte2"} & set(escenario.tags)) == 1, f"{escenario.name}: {sorted(escenario.tags)}"
            assert any(re.fullmatch(r"SC-\d{3}", t) for t in escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
    assert (escenarios, casos) == (61, 84), (escenarios, casos)
    assert por_archivo == {"arranque_y_llegada": 15, "p2_en_paralelo": 5, "memoria_de_la_pestana": 11,
                           "memoria_que_se_vacia": 11, "precarga_del_menu": 7, "esqueleto_p2": 7,
                           "esqueleto_p5_p6_p7": 5}
    assert historias == {f"US-{n}" for n in range(190, 197)}


def _destino_de_la_020(escenario: Any) -> str:
    """Dónde corre un escenario de la 020: pytest-bdd, Vitest (@delegado_a_vitest) o Playwright (@playwright)."""
    marcas = [t for t in ("delegado_a_vitest", "playwright") if t in escenario.tags]
    assert len(marcas) <= 1, f"{escenario.name}: {sorted(escenario.tags)}"
    return {"delegado_a_vitest": "vitest", "playwright": "playwright"}.get(marcas[0] if marcas else "", "pytest-bdd")


def test_la_spec_020_trae_54_escenarios_con_83_casos_15_van_a_pytest_bdd_39_a_vitest_y_ninguno_a_playwright() -> None:
    # T160 de specs/020-textos-sin-ia/tasks.md. Cada escenario lleva @spec020, @corte1 y una sola historia de las que
    # spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a Playwright, nunca a dos. Los 15 de pytest-bdd tienen 26
    # casos, los 46 de Vitest 67 y el de Playwright 2. Las doce historias, de US-220 a US-233 sin US-... faltantes, tienen
    # al menos un escenario. Cambio del 2026-12-10 (spec 021). Salen de P4 las tarjetas, la rejilla y su leyenda, así que se
    # retiran dos escenarios de leyendas.feature, cinco de respuesta_de_la_meta_sin_excedente.feature, entre ellos el de
    # Playwright, y uno de documentos_y_guardas.feature. Antes eran 62 escenarios con 95 casos, 46 de Vitest con 67 casos y
    # uno de Playwright con 2.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    casos_por_destino = dict.fromkeys(destinos, 0)
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_020, SPEC_020, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_020[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            propios = sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            casos += propios
            assert {"spec020", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            destino = _destino_de_la_020(escenario)
            destinos[destino] += 1
            casos_por_destino[destino] += propios
    assert escenarios == 54, escenarios
    assert por_archivo == {"cifras_con_su_unidad": 5, "constancia_y_enlaces": 10, "coordinacion": 5,
                           "documentos_y_guardas": 9, "franja_y_hallazgos": 9, "leyendas": 1,
                           "nivel_en_p3_y_constancia": 3, "respuesta_de_la_meta_sin_excedente": 4, "siglas_y_export": 8}
    assert destinos == {"pytest-bdd": 15, "vitest": 39, "playwright": 0}, destinos
    assert casos_por_destino == {"pytest-bdd": 26, "vitest": 57, "playwright": 0}, casos_por_destino
    assert casos == 83
    assert historias == {f"US-{n}" for n in range(220, 234)}


def test_cada_escenario_de_pytest_bdd_de_la_spec_020_tiene_su_paso() -> None:
    # T160 y T170 a T176 de specs/020-textos-sin-ia/tasks.md. Los 15 escenarios sin @delegado_a_vitest ni @playwright los
    # atan los módulos de tests/aceptacion/pasos/, y un título que ningún módulo enlaza con @scenario no corre en ninguna
    # parte. Ningún título de pytest-bdd se repite en el archivo de otra spec.
    enlazados = _titulos_enlazados()
    del_back = [(ruta, e) for ruta in SPEC_020 for e in _feature(ruta).scenarios.values()
                if _destino_de_la_020(e) == "pytest-bdd"]
    assert len(del_back) == 15
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_020 for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in del_back if e.name in otros] == []
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_la_spec_021_trae_55_escenarios_con_68_casos_4_van_a_pytest_bdd_41_a_vitest_y_10_a_playwright() -> None:
    # T230 de specs/021-p4-tabla-y-pestanas/tasks.md. Cada escenario lleva @spec021, @corte1 y una sola historia de las que
    # spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a Playwright, nunca a dos. Los cuatro de pytest-bdd son los
    # de la ruta 13 de US-241, y las ocho historias, de US-240 a US-247, tienen al menos un escenario. Ningún título de la
    # 021 se repite en el archivo de otra spec. Cambio del 2026-12-11 (J-181, T283). Suma barra_del_logro.feature, con 6
    # escenarios y 8 casos, y un escenario en documentos.feature, así que pasa de 47 escenarios con 56 casos a 54 con 65, de 34
    # a 40 en Vitest (de 41 a 48 casos) y de 9 a 10 en Playwright (de 11 a 13 casos), y US-300 es la novena historia. La
    # revisión del mismo día suma a barra_del_logro.feature el escenario del PI en ámbar, así que quedan 55 escenarios con 66
    # casos y 41 en Vitest (49 casos). La tarde del mismo día, AD-327 cambia «Con resultados provisionales el bloque de
    # cifras lo dice» por un esquema de tres casos, así que quedan 68 casos y 51 en Vitest, y J-182 cambia solo pasos.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    casos_por_destino = dict.fromkeys(destinos, 0)
    del_back: list[str] = []
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_021, SPEC_021, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_021[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            propios = sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            casos += propios
            assert {"spec021", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            destino = _destino_de_la_020(escenario)
            destinos[destino] += 1
            casos_por_destino[destino] += propios
            if destino == "pytest-bdd":
                del_back.append(escenario.name)
    assert (escenarios, casos) == (55, 68), (escenarios, casos)
    assert por_archivo == {"descripcion_del_pi": 9, "tabla_sola": 6, "pestanas_por_pi": 15, "documentos": 4,
                           "columna_centrada": 6, "cifras_junto_a_la_escritura": 8, "barra_del_logro": 7}
    assert destinos == {"pytest-bdd": 4, "vitest": 41, "playwright": 10}, destinos
    assert casos_por_destino == {"pytest-bdd": 4, "vitest": 51, "playwright": 13}, casos_por_destino
    assert historias == {f"US-{n}" for n in (*range(240, 248), 300)}
    propios_021 = {e.name for ruta in SPEC_021 for e in _feature(ruta).scenarios.values()}
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_021 for e in _feature(ruta).scenarios.values()}
    assert sorted(propios_021 & otros) == []
    assert len(del_back) == 4


def test_la_spec_022_trae_267_escenarios_con_403_casos_206_van_a_pytest_bdd_55_a_vitest_y_6_a_playwright() -> None:
    # T310 de specs/022-r18-oficial/tasks.md. Cada escenario lleva @spec022, un corte (@corte1 en 249 y @corte2 en 18, los
    # de US-268, US-266 y US-301), una sola historia de las que spec.md asigna a su archivo y un solo ejecutor: pytest-bdd, Vitest
    # (@delegado_a_vitest) o Playwright (@playwright). La enmienda J-191 del 2026-12-15 suma un escenario y un caso a
    # analisis_borrador_y_declaracion. Los 206 de pytest-bdd traen 318 casos, y cuatro de ellos llevan
    # @manual_local porque leen el adjunto o piden abrir el libro en Microsoft Excel. Las 29 historias, de US-260 a US-287 y US-301,
    # tienen al menos un escenario. Ningún título de la 022 se repite en el archivo de otra spec.
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    casos_por_archivo: dict[str, int] = {}
    cortes = {"corte1": 0, "corte2": 0}
    manuales = 0
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    casos_por_destino = dict.fromkeys(destinos, 0)
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_022, SPEC_022, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_022[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            propios = sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            casos += propios
            casos_por_archivo[nombre] = casos_por_archivo.get(nombre, 0) + propios
            assert "spec022" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
            [corte] = [t for t in escenario.tags if t in cortes]
            cortes[corte] += 1
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            manuales += "manual_local" in escenario.tags
            destino = _destino_de_la_020(escenario)
            destinos[destino] += 1
            casos_por_destino[destino] += propios
    assert (escenarios, casos) == (267, 403), (escenarios, casos)
    assert por_archivo == {"r18_curso_listo": 17, "analisis_base": 21, "analisis_borrador_y_declaracion": 52,
                           "analisis_vigencia": 14, "r18_descarga_oficial": 15, "r18_plantilla": 15,
                           "r18_hojas_oficiales": 31, "r18_marcas_y_constancia": 19,
                           "r18_resumen_por_categorias": 19, "p12_entrada_y_estados": 24, "p12_ayuda_y_analisis": 32,
                           "humo_r18_oficial": 5, "r17_recuadro_sig": 3}, por_archivo
    assert casos_por_archivo == {"r18_curso_listo": 22, "analisis_base": 58, "analisis_borrador_y_declaracion": 89,
                                 "analisis_vigencia": 14, "r18_descarga_oficial": 24, "r18_plantilla": 22,
                                 "r18_hojas_oficiales": 34, "r18_marcas_y_constancia": 27,
                                 "r18_resumen_por_categorias": 25, "p12_entrada_y_estados": 33,
                                 "p12_ayuda_y_analisis": 47, "humo_r18_oficial": 5, "r17_recuadro_sig": 3}, casos_por_archivo
    assert cortes == {"corte1": 249, "corte2": 18}, cortes
    assert destinos == {"pytest-bdd": 206, "vitest": 55, "playwright": 6}, destinos
    assert casos_por_destino == {"pytest-bdd": 318, "vitest": 79, "playwright": 6}, casos_por_destino
    assert manuales == 4
    assert historias == {f"US-{n}" for n in (*range(260, 288), 301)}
    propios_022 = [e.name for ruta in SPEC_022 for e in _feature(ruta).scenarios.values()]
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_022 for e in _feature(ruta).scenarios.values()}
    assert sorted(set(propios_022) & otros) == []


def test_cada_escenario_de_pytest_bdd_de_la_spec_022_tiene_su_paso() -> None:
    # T310 de specs/022-r18-oficial/tasks.md, que se cierra cuando T320 a T380 dejan sus módulos de pasos. Los 206 escenarios
    # sin @delegado_a_vitest ni @playwright los atan los módulos de tests/aceptacion/pasos/ (test_analisis_base_feature.py,
    # test_r18_curso_listo_feature.py, test_analisis_vigencia_feature.py, test_analisis_borrador_y_declaracion_feature.py,
    # test_r18_plantilla_feature.py, test_r18_hojas_oficiales_feature.py, test_r18_marcas_y_constancia_feature.py,
    # test_r18_resumen_por_categorias_feature.py, test_r18_descarga_oficial_feature.py y
    # test_r17_recuadro_sig_feature.py), y un título que ningún módulo
    # enlaza con @scenario no corre en ninguna parte. Ningún título de pytest-bdd se repite en la 022 ni en el archivo de otra spec.
    enlazados = _titulos_enlazados()
    del_back = [(ruta, e) for ruta in SPEC_022 for e in _feature(ruta).scenarios.values()
                if _destino_de_la_020(e) == "pytest-bdd"]
    assert len(del_back) == 206
    nombres = [e.name for _, e in del_back]
    assert sorted({n for n in nombres if nombres.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_022 for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in del_back if e.name in otros] == []
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_la_spec_023_trae_32_escenarios_con_55_casos_27_van_a_pytest_bdd_y_5_a_vitest() -> None:
    # T402 de specs/023-notas-completas/tasks.md. Cada escenario lleva @spec023, @corte1 y una sola historia de las que
    # spec.md asigna a su archivo, y va a pytest-bdd o a Vitest (@delegado_a_vitest), nunca a las dos. Los cinco de Vitest son
    # los de consejo_y_antes_de_subir.feature, que cambian el Front. Las once historias, de US-289 a US-299, tienen al menos
    # un escenario, y ningún título de la 023 se repite en el archivo de otra spec. La enmienda del 2026-12-14 suma
    # aprobar_reglas.feature, con US-310 y sus 5 escenarios y 15 casos en pytest-bdd (T490).
    escenarios, casos, historias = 0, 0, set()
    por_archivo: dict[str, int] = {}
    destinos = {"pytest-bdd": 0, "vitest": 0, "playwright": 0}
    casos_por_destino = dict.fromkeys(destinos, 0)
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_023, SPEC_023, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_023[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            escenarios += 1
            por_archivo[nombre] = por_archivo.get(nombre, 0) + 1
            propios = sum(len(t.examples) for t in escenario.examples) if escenario.templated else 1
            casos += propios
            assert {"spec023", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            destino = _destino_de_la_020(escenario)
            destinos[destino] += 1
            casos_por_destino[destino] += propios
    assert (escenarios, casos) == (32, 55), (escenarios, casos)
    assert por_archivo == {"casilla_vacia": 10, "sin_la_regla": 4, "consejo_y_antes_de_subir": 5, "regla_y_base": 8,
                           "aprobar_reglas": 5}
    assert destinos == {"pytest-bdd": 27, "vitest": 5, "playwright": 0}, destinos
    assert casos_por_destino == {"pytest-bdd": 50, "vitest": 5, "playwright": 0}, casos_por_destino
    assert historias == {f"US-{n}" for n in range(289, 300)} | {"US-310"}
    propios_023 = {e.name for ruta in SPEC_023 for e in _feature(ruta).scenarios.values()}
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_023 for e in _feature(ruta).scenarios.values()}
    assert sorted(propios_023 & otros) == []


def test_la_spec_024_trae_sus_escenarios_con_su_historia_y_los_del_back_tienen_su_paso_de_pytest_bdd() -> None:
    # T534 de specs/024-entregables-por-so/tasks.md. Cada escenario lleva @spec024, @corte1 y una sola historia de las que spec.md asigna a
    # su archivo, y va a pytest-bdd, a Vitest (@delegado_a_vitest) o a Playwright (@playwright), nunca a dos. Las nueve historias, de
    # US-311 a US-319, tienen al menos un escenario, ningún título se repite en el archivo de otra spec, y todo escenario de pytest-bdd
    # tiene su @scenario en algún módulo de pasos.
    historias, del_back = set(), []
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_024, SPEC_024, strict=True):
        propias = {f"US-{n}" for n in HISTORIAS_DE_LA_SPEC_024[nombre]}
        for escenario in _feature(ruta).scenarios.values():
            assert {"spec024", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            [historia] = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert historia in propias, f"{nombre}: «{escenario.name}» lleva {historia}"
            historias.add(historia)
            if _destino_de_la_020(escenario) == "pytest-bdd":
                del_back.append((ruta, escenario))
    assert historias == {f"US-{n}" for n in range(311, 320)}
    assert {ruta.rsplit("/", 1)[1] for ruta, _ in del_back} == {f"{n}.feature" for n in HISTORIAS_DE_LA_SPEC_024
                                                                if n not in ("pantalla_zip_por_so_en_p7", "enlace_r17_por_so")}
    nombres = [e.name for _, e in del_back]
    assert sorted({n for n in nombres if nombres.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_024 for e in _feature(ruta).scenarios.values()}
    assert [e.name for _, e in del_back if e.name in otros] == []
    enlazados = _titulos_enlazados()
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_la_spec_025_trae_sus_escenarios_con_su_historia_y_su_corte() -> None:
    # T622 de specs/025-mi-siguiente-paso/tasks.md. Cada escenario lleva @spec025, el corte de su entrega (@corte1 de US-320 a US-334 y
    # de US-381 a US-383, y @corte2 de US-335 a US-342) y la historia que spec.md asigna a su archivo, y va a pytest-bdd, a Vitest o a
    # Playwright, nunca a dos. Las 26 historias tienen al menos un escenario y ningún título se repite en el archivo de otra spec.
    # Desde T635, cada escenario @corte1 que va a pytest-bdd (16, de US-320 y US-321) tiene su @scenario en un módulo de pasos, y desde
    # T735 también cada escenario @corte2 que va a pytest-bdd (17, de US-335 a US-337: 6 de registro_de_descargas_r17, 3 de
    # registro_de_descargas_r18 y 8 de lo_descargado).
    # Cambio del 2026-12-19 (FR-350). Cuatro escenarios de Vitest de historias del corte 1 (US-324, US-327, US-328 y US-329) pasaron a
    # @corte2 porque dependen de lo descargado, que llega con la entrega 2. Un escenario de una historia del corte 1 puede ser @corte2
    # solo si va a Vitest o a Playwright, así que el conteo de pytest-bdd de cada corte no cambia.
    # Cambio del 2026-12-18 (T951). La enmienda del acceso al R-18 suma US-381 a US-383, que van a la entrega 1 (@corte1) y solo a
    # Vitest o a Playwright, así que el conteo de los escenarios @corte1 de pytest-bdd sigue en 16.
    historias = set()
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_025, SPEC_025, strict=True):
        [numero] = HISTORIAS_DE_LA_SPEC_025[nombre]
        corte = "corte1" if numero <= 334 or numero >= 381 else "corte2"
        for escenario in _feature(ruta).scenarios.values():
            destino = _destino_de_la_020(escenario)
            if corte == "corte1" and "corte2" in escenario.tags:
                assert destino != "pytest-bdd" and "corte1" not in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
                escenario_corte = "corte2"
            else:
                escenario_corte = corte
            assert {"spec025", escenario_corte} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            assert [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)] == [f"US-{numero}"], f"{nombre}: «{escenario.name}»"
            historias.add(numero)
    assert historias == set(range(320, 343)) | set(range(381, 384))
    propios = [e.name for ruta in SPEC_025 for e in _feature(ruta).scenarios.values()]
    assert sorted({n for n in propios if propios.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_025 for e in _feature(ruta).scenarios.values()}
    assert sorted(set(propios) & otros) == []
    enlazados = _titulos_enlazados()
    del_back = [(ruta, e) for ruta in SPEC_025 for e in _feature(ruta).scenarios.values()
                if "corte1" in e.tags and not {"delegado_a_vitest", "playwright"} & set(e.tags)]
    assert len(del_back) == 16
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []
    del_back_2 = [(ruta, e) for ruta in SPEC_025 for e in _feature(ruta).scenarios.values()
                  if "corte2" in e.tags and _destino_de_la_020(e) == "pytest-bdd"]
    assert len(del_back_2) == 17
    assert sorted({ruta.rsplit("/", 1)[1] for ruta, _ in del_back_2}) == [
        "lo_descargado.feature", "registro_de_descargas_r17.feature", "registro_de_descargas_r18.feature"]
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back_2 if e.name not in enlazados] == []


def test_la_spec_026_trae_sus_escenarios_con_su_historia() -> None:
    # T772 de specs/026-tablero-por-rol/tasks.md. Cada escenario lleva @spec026, @corte1 (la spec tiene una sola entrega) y
    # la historia que spec.md asigna a su archivo, y va a pytest-bdd o a Vitest, nunca a los dos ni a Playwright, que llega
    # con el humo de T820. Las 19 historias, de US-343 a US-361, tienen al menos un escenario y ningún título se repite en
    # el archivo de otra spec. Solo los 11 escenarios de ruta_28_del_profesor.feature e indicadores_de_la_ruta_28.feature
    # van a pytest-bdd, y desde T787 cada uno tiene su @scenario en un módulo de pasos (test_ruta_28_del_profesor_feature.py y
    # test_indicadores_de_la_ruta_28_feature.py).
    historias, destinos = set(), {"pytest-bdd": [], "vitest": [], "playwright": []}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_026, SPEC_026, strict=True):
        [numero] = HISTORIAS_DE_LA_SPEC_026[nombre]
        for escenario in _feature(ruta).scenarios.values():
            assert {"spec026", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            propia = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert propia == [f"US-{numero}"], f"{nombre}: «{escenario.name}»"
            destinos[_destino_de_la_020(escenario)].append(nombre)
            historias.add(numero)
    assert historias == set(range(343, 362)) | {399}  # US-399 es de la enmienda del 2026-12-24 (ABET-15)
    assert sorted(set(destinos["pytest-bdd"])) == ["indicadores_de_la_ruta_28", "ruta_28_del_profesor"]
    assert len(destinos["pytest-bdd"]) == 11
    assert destinos["playwright"] == []
    propios = [e.name for ruta in SPEC_026 for e in _feature(ruta).scenarios.values()]
    assert sorted({n for n in propios if propios.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_026 for e in _feature(ruta).scenarios.values()}
    assert sorted(set(propios) & otros) == []
    enlazados = _titulos_enlazados()
    del_back = [(ruta, e) for ruta in SPEC_026 for e in _feature(ruta).scenarios.values()
                if _destino_de_la_020(e) == "pytest-bdd"]
    assert len(del_back) == 11
    assert [f"{ruta.rsplit('/', 1)[1]}: {e.name}" for ruta, e in del_back if e.name not in enlazados] == []


def test_la_spec_027_trae_sus_escenarios_con_su_historia() -> None:
    # T862 de specs/027-trabajos-de-los-alumnos/tasks.md. Cada escenario lleva @spec027, @corte1 (la spec tiene una sola entrega) y
    # la historia que spec.md asigna a su archivo, y va a pytest-bdd o a Vitest, nunca a los dos ni a Playwright, que llega con el
    # humo de T915. Las 19 historias, de US-362 a US-380 (esta por la enmienda del 2026-12-18), tienen al menos un escenario y
    # ningún título se repite en el archivo de otra spec. Solo los 38 escenarios de los cinco archivos del Back van a pytest-bdd, y
    # su @scenario en un módulo de pasos llega con T871.
    historias, destinos = set(), {"pytest-bdd": [], "vitest": [], "playwright": []}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_027, SPEC_027, strict=True):
        [numero] = HISTORIAS_DE_LA_SPEC_027[nombre]
        for escenario in _feature(ruta).scenarios.values():
            assert {"spec027", "corte1"} <= set(escenario.tags), f"{escenario.name}: {sorted(escenario.tags)}"
            propia = [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)]
            assert propia == [f"US-{numero}"], f"{nombre}: «{escenario.name}»"
            destinos[_destino_de_la_020(escenario)].append(nombre)
            historias.add(numero)
    assert historias == set(range(362, 381))
    assert sorted(set(destinos["pytest-bdd"])) == sorted(["ruta_32_de_los_evaluados", "quien_cuenta_como_evaluado", "plantilla_del_curso",
                                                          "ruta_33_guardar_el_avance", "trabajos_en_la_ruta_17"])
    assert len(destinos["pytest-bdd"]) == 38
    assert len(destinos["vitest"]) == 93
    assert destinos["playwright"] == []
    propios = [e.name for ruta in SPEC_027 for e in _feature(ruta).scenarios.values()]
    assert sorted({n for n in propios if propios.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_027 for e in _feature(ruta).scenarios.values()}
    assert sorted(set(propios) & otros) == []


def test_la_spec_028_trae_sus_escenarios_con_su_historia_y_su_entrega() -> None:
    # T962 de specs/028-avisos-y-mensajes/tasks.md. Cada escenario lleva @spec028, la historia que spec.md asigna a su archivo y la
    # entrega de esa historia, @corte1 de US-384 a US-391 (ABET-17) y @corte2 de US-392 a US-398 (ABET-18). Los de pytest-bdd de la
    # entrega 1 reciben su @scenario con T966 a T969, y los de la entrega 2 con T987. Ningún título se repite en otra spec.
    # La decisión sobre J-222 del 2026-12-24 retira dos escenarios de Vitest de consulta_periodica.feature, y la entrega 2 queda con 31.
    historias, destinos = set(), {corte: Counter() for corte in ("corte1", "corte2", "corte4")}
    for nombre, ruta in zip(HISTORIAS_DE_LA_SPEC_028, SPEC_028, strict=True):
        [numero] = HISTORIAS_DE_LA_SPEC_028[nombre]
        entrega = "corte1" if numero <= 391 else "corte2" if numero <= 398 else "corte4"
        for escenario in _feature(ruta).scenarios.values():
            assert "spec028" in escenario.tags, f"{escenario.name}: {sorted(escenario.tags)}"
            assert [t for t in escenario.tags if t.startswith("corte")] == [entrega], f"{nombre}: «{escenario.name}»"
            assert [t for t in escenario.tags if re.fullmatch(r"US-\d{3}", t)] == [f"US-{numero}"], f"{nombre}: «{escenario.name}»"
            destinos[entrega][_destino_de_la_020(escenario)] += 1
            historias.add(numero)
    assert historias == set(range(384, 399)) | set(range(400, 406))
    assert destinos == {"corte1": {"pytest-bdd": 52, "vitest": 48, "playwright": 2},
                        "corte2": {"pytest-bdd": 52, "vitest": 31, "playwright": 1},
                        "corte4": {"pytest-bdd": 35, "vitest": 9, "playwright": 1}}
    propios = [e.name for ruta in SPEC_028 for e in _feature(ruta).scenarios.values()]
    assert sorted({n for n in propios if propios.count(n) > 1}) == []
    otros = {e.name for ruta in _ARMADAS if ruta not in SPEC_028 for e in _feature(ruta).scenarios.values()}
    assert sorted(set(propios) & otros) == []
