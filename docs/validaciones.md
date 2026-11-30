# Plan de validación

| Prueba | Condición | Resultado esperado | Evidencia / estado |
|---|---|---|---|
| Conexión | GET `/api/health` | Respuesta `status=ok` y base `etl_lluvias` | Pendiente ejecutar con PostgreSQL local |
| Granularidad | Una fila por localidad y escenario | `filas = localidades_unicas` | `database/validaciones.sql`, consulta 1 |
| KPI | Consultar BASE | Coinciden con cálculo SQL independiente | `database/validaciones.sql`, consulta 2 |
| Ranking | Recalcular ROW_NUMBER | Ninguna fila discrepante | `database/validaciones.sql`, consulta 3 |
| Duplicado | BASE vs DUPLICADO_HTML | IPM, clase y posición idénticos | `database/validaciones.sql`, consulta 4 |
| Cambio lluvia | BASE vs CAMBIO_LLUVIA | Se identifica la localidad editada y sus diferencias | `database/validaciones.sql`, consulta 5 |
| Filtros | Provincia/clase/localidad sin coincidencias | Tabla vacía con mensaje, sin error de interfaz | Probar en navegador |
| Simulador | Cambiar umbrales | Recalcula en memoria; no escribe en PostgreSQL | Probar y contrastar con SQL equivalente |

**Importante:** las pruebas marcadas como pendientes requieren ejecutar el stack contra la base de datos que carga el notebook. No se declaran superadas hasta guardar capturas/resultados reales.
