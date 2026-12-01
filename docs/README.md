# Índice de evidencias del proyecto BI

Las siguientes capturas respaldan las pruebas técnicas y funcionales documentadas en [`../validaciones.md`](../validaciones.md).

| Archivo | Tipo | Descripción |
|---|---|---|
| `01_docker_ps.png` | Consola | Estado de los contenedores Docker. |
| `02_health.png` | Consola | Conexión de la API con PostgreSQL. |
| `03_integridad_granularidad.png` | Consola SQL | Integridad y granularidad de los escenarios. |
| `04_kpi_dashboard_base.png` | Interfaz | Indicadores KPI del escenario BASE. |
| `05_filtro_guayas_dashboard.png` | Interfaz | Dashboard con filtro de provincia Guayas. |
| `06_filtro_guayas_dashboard_detalle.png` | Interfaz | Detalle de localidades filtradas. |
| `07_filtro_guayas_sql.png` | Consola SQL | Contraste SQL del filtro Guayas. |
| `08_simulador_caso1_dashboard.png` | Consola SQL | Consulta equivalente del simulador, caso 1 (IPM alto = 6). |
| `09_simulador_caso2_dashboard.png` | Interfaz | Tabla de resultados del simulador, caso 2 (primer corte = 5 mm), versión previa a las tarjetas de resumen. |
| `10_lluvia_maxima_analisis.png` | Interfaz | Análisis de lluvias: lluvia máxima de 33 mm en BASE. |
| `11_comparacion_escenarios_sql.png` | Consola SQL | Comparación SQL de los escenarios. |
| `12_ranking_localidades_sql.png` | Consola SQL | Ranking de Manta y Durán en los tres escenarios. |
| `13_comparacion_duplicados_sql.png` | Consola SQL | Comparación BASE y DUPLICADO_HTML. |
| `14_validacion_deduplicacion_etl.png` | Notebook | Prueba de deduplicación en el ETL. |
| `15_comparacion_resultados_base_duplicado.png` | Notebook | Comparación de resultados BASE y DUPLICADO_HTML. |
| `16_simulador_ipm_alta_6_validado.png` | Consola (API) | Respuesta `summary` de `/api/simulate`, caso 1. |
| `17_simulador_corte_1_5_validado.png` | Consola (API) | Respuesta `summary` de `/api/simulate`, caso 2. |

## Nota

Las evidencias corresponden a las ejecuciones realizadas durante la validación del proyecto. Los archivos se conservan en formato PNG. No se incluye una captura de la interfaz del simulador con las tarjetas de resumen actuales.
