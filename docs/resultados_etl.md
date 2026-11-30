# Resultados de ejecución del ETL

Se ejecutó el notebook `Proyecto_ETL_INAMHI.ipynb` con `FORZAR_DESCARGA=False` y las copias locales incluidas en el proyecto. La ejecución completa finalizó correctamente y las aserciones de los dos escenarios de prueba pasaron. Esta ejecución se realizó sin `DATABASE_URL`; por tanto, valida la lógica ETL en memoria, pero no demuestra todavía la persistencia en PostgreSQL ni el funcionamiento end-to-end de la API.

## Controles de extracción e integración

| Control | Resultado |
|---|---:|
| Páginas INAMHI | 3 |
| Enlaces extraídos | 176 |
| Enlaces duplicados eliminados | 20 |
| Enlaces únicos | 156 |
| Tarjetas de alerta capturadas | 7 |
| Alertas duplicadas eliminadas en BASE | 4 |
| Alertas únicas | 3 |
| Filas horarias Open-Meteo | 576 |
| Duplicados horarios | 0 |
| Localidades del catálogo | 12 |
| Localidades integradas | 12 |
| Localidades excluidas por insuficiencia horaria | 0 |

## Resultado BASE

| Clasificación | Localidades |
|---|---:|
| ALTA | 7 |
| MEDIA | 3 |
| BAJA | 2 |

| Posición | Localidad | Lluvia 24 h (mm) | Puntos alerta | IPM |
|---:|---|---:|---:|---:|
| 1 | Durán | 33,0 | 4 | 6 |
| 2 | Manta | 32,3 | 4 | 6 |
| 3 | Cuenca | 23,2 | 4 | 5 |
| 4 | Santo Domingo | 20,3 | 4 | 5 |
| 5 | Guayaquil | 17,1 | 4 | 5 |

## Pruebas de escenarios

- **CAMBIO_LLUVIA:** Manta pasa de 32,3 a 75,0 mm; IPM 6→7; posición 2→1. Aserciones superadas.
- **DUPLICADO_HTML:** tarjetas duplicadas 4→5; alertas únicas 3→3; IPM, clasificación y posición idénticos a BASE. Aserciones superadas.
- **Sensibilidad de corte_2 30→40 mm:** 2 de 12 localidades cambian IPM, clase o posición; el Top 5 no cambia.
- **Sensibilidad de ipm_alta 5→6:** la cantidad clasificada ALTA baja de 7 a 2.

## Pendiente de confirmar

1. Ejecutar el notebook con `DATABASE_URL` configurada para cargar los tres escenarios en `fact_prioridad_lluvias`.
2. Comprobar `/api/health`, `/api/scenarios` y `/api/dashboard` con PostgreSQL real.
3. Comparar los KPI del dashboard con `database/validaciones.sql`.
4. Guardar capturas de la aplicación y evidencia de las consultas SQL.
