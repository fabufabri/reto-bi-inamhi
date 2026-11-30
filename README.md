# INAMHI BI – Reto del ETL al dashboard decisional

Aplicación web de inteligencia de negocios que transforma los datos integrados de **INAMHI (HTML)** y **Open-Meteo (JSON)** en indicadores, visualizaciones, comparación de escenarios y simulaciones para apoyar la priorización académica de localidades de Ecuador ante lluvias previstas para las próximas 24 horas.

> **Alcance y advertencia:** el Índice de Prioridad de Monitoreo (IPM) es una regla académica y experimental. No constituye una alerta oficial, no predice inundaciones y no reemplaza los avisos de INAMHI ni las indicaciones de las autoridades.

## 1. Problema de negocio

La información meteorológica procedente de distintas fuentes requiere integración y análisis para facilitar su interpretación. Este proyecto integra información de INAMHI y Open-Meteo mediante un proceso ETL y la presenta en una aplicación web para explorar localidades, comparar escenarios y evaluar cómo cambian las prioridades cuando se modifican los parámetros de decisión.

**Audiencia:** usuarios académicos y analistas que necesitan explorar los resultados del proceso ETL.

**Objetivo:** identificar localidades con mayor prioridad relativa de monitoreo según la regla IPM definida para el proyecto.

## 2. Tecnologías

- **ETL:** Python y Jupyter Notebook.
- **Fuentes:** páginas HTML de INAMHI y respuestas JSON de Open-Meteo.
- **Frontend:** React, Vite, Recharts y Lucide.
- **Backend:** Python, FastAPI, SQLAlchemy y psycopg.
- **Base de datos:** PostgreSQL 16.
- **Contenedores:** Docker y Docker Compose.

## 3. Arquitectura

```text
INAMHI (HTML) ─┐
               ├─> ETL Python / Jupyter ─> PostgreSQL
Open-Meteo ────┘                              │
                                             ▼
React + Recharts <── HTTP / API ── FastAPI + SQLAlchemy
```

La tabla analítica utilizada por el dashboard es `fact_prioridad_lluvias`. Su granularidad es una fila por localidad y escenario.

## 4. Estructura del repositorio

```text
proyecto_etl_dashboard/
├── app/
│   ├── backend/
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── frontend/
│       ├── src/
│       ├── package.json
│       ├── nginx.conf
│       └── Dockerfile
├── data/
│   ├── originales/
│   ├── escenarios/
│   └── salidas/
├── database/
│   ├── schema.sql
│   ├── datos.sql
│   └── validaciones.sql
├── docs/
│   ├── diseno.md
│   ├── escenarios.md
│   ├── hallazgos.md
│   ├── indicadores.md
│   ├── resultados_etl.md
│   ├── validaciones.md
│   └── wireframe.svg
├── screenshots/
│   ├── dashboard.png
│   ├── analisis.png
│   ├── escenarios.png
│   └── simulador.png
├── Proyecto_ETL_INAMHI.ipynb
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── .gitignore
```

## 5. Escenarios

El proceso contempla tres escenarios independientes:

| Escenario | Descripción |
|---|---|
| `BASE` | Datos originales integrados de INAMHI y Open-Meteo. |
| `CAMBIO_LLUVIA` | Variante experimental que modifica un dato horario de precipitación para evaluar el efecto en la priorización. |
| `DUPLICADO_HTML` | Variante que incorpora un duplicado HTML para comprobar que la limpieza evita alterar los resultados. |

En la ejecución documentada en este proyecto se almacenaron 12 localidades por escenario (36 filas en total). Los escenarios no representan períodos temporales ni deben sumarse como una única población.

Consulta [docs/escenarios.md](docs/escenarios.md) para los detalles y limitaciones.

## 6. Funcionalidades del dashboard

- Cinco indicadores clave (KPI) y ranking de localidades.
- Gráficos de comparación, composición por clasificación, relación lluvia/IPM y resumen provincial.
- Selector de escenario.
- Filtros por provincia, clasificación y localidad.
- Comparación de `BASE`, `CAMBIO_LLUVIA` y `DUPLICADO_HTML`.
- Simulador de parámetros de lluvia, umbrales IPM y puntuación de alerta extrema.
- Tabla de detalle y sección de hallazgos y acciones.
- API para consultar salud, escenarios, filtros, dashboard, comparación, simulación y validación.

La simulación se realiza en memoria y no modifica permanentemente los registros almacenados en PostgreSQL.

## 7. Requisitos previos

- Windows, Linux o macOS.
- Docker Desktop o Docker Engine con Docker Compose.
- Git (para clonar el repositorio).
- El proyecto ETL original disponible y ejecutado si se utiliza la configuración Docker actual descrita a continuación.

## 8. Configuración y ejecución con Docker

### 8.1 Importante: modo de integración actual

El `docker-compose.yml` incluido en este repositorio está configurado para **integrarse con la infraestructura ETL existente**. Utiliza la red Docker externa `proyecto_etl_default` y el contenedor PostgreSQL `etl_lluvias_db`. Por tanto, no es una configuración autónoma si se clona únicamente este repositorio.

Primero debe estar levantado el proyecto ETL que crea esa red y el contenedor PostgreSQL. En el equipo donde se desarrolló, la infraestructura ETL expone PostgreSQL en el puerto `5433`.

### 8.2 Configurar credenciales

Crea un archivo `.env` en la raíz a partir de `.env.example` y configura `POSTGRES_PASSWORD` con la contraseña que corresponde al contenedor PostgreSQL existente.

No publiques `.env`. El archivo está excluido mediante `.gitignore`.

### 8.3 Levantar el dashboard

Desde la raíz del repositorio:

```powershell
docker compose -p inamhi_bi up --build -d
```

Comprobar los contenedores:

```powershell
docker ps
```

Servicios del dashboard:

| Servicio | URL local |
|---|---|
| Frontend INAMHI BI | http://localhost:8081 |
| Documentación de FastAPI | http://localhost:8001/docs |
| Health check | http://localhost:8001/api/health |

La API se conecta al contenedor PostgreSQL mediante la red Docker compartida. No se crea un segundo contenedor de base de datos con esta configuración.

### 8.4 Detener solamente el dashboard

```powershell
docker compose -p inamhi_bi down
```

Este comando corresponde al proyecto Compose `inamhi_bi`. No ejecutar `docker compose down` desde la carpeta del ETL si se desea conservar sus servicios activos.

## 9. Inicialización o restauración de PostgreSQL

Los scripts incluidos permiten reconstruir la tabla analítica en una base PostgreSQL compatible.

`database/schema.sql` contiene la definición de estructura y `database/datos.sql` contiene los registros exportados para los escenarios. `database/validaciones.sql` incluye consultas de comprobación.

En una instalación nueva, crea primero la base y el usuario con credenciales propias. Después ejecuta los scripts en este orden, sustituyendo los valores de conexión:

```bash
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/schema.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/datos.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/validaciones.sql
```

Los comandos anteriores presuponen que PostgreSQL ya está creado, accesible y que el usuario tiene permisos. No contienen la creación de un servidor PostgreSQL ni sustituyen la configuración de credenciales.

Para regenerar los resultados desde el proceso ETL, abre `Proyecto_ETL_INAMHI.ipynb` en Jupyter y ejecuta las celdas en orden. **Atención:** el notebook recrea la tabla `fact_prioridad_lluvias`; no lo ejecutes durante una demostración o consulta que dependa de esa tabla.

## 10. API

| Método | Ruta | Función |
|---|---|---|
| GET | `/api/health` | Verifica conectividad con PostgreSQL. |
| GET | `/api/scenarios` | Lista los escenarios cargados. |
| GET | `/api/filters` | Devuelve valores disponibles para filtros. |
| GET | `/api/dashboard` | Devuelve KPI, ranking y agregaciones. |
| GET | `/api/compare` | Compara los escenarios. |
| POST | `/api/simulate` | Ejecuta una simulación en memoria. |
| GET | `/api/validation` | Devuelve un resumen de control por escenario. |

Documentación interactiva: http://localhost:8001/docs

## 11. Evidencias de la aplicación

### Resumen ejecutivo

![Dashboard principal](screenshots/dashboard.png)

### Análisis y filtros

![Análisis](screenshots/analisis.png)

### Comparación de escenarios

![Escenarios](screenshots/escenarios.png)

### Simulador de decisiones

![Simulador](screenshots/simulador.png)

## 12. Documentación complementaria

- [Diseño, audiencia y arquitectura](docs/diseno.md)
- [Diccionario de indicadores KPI](docs/indicadores.md)
- [Definición y comparación de escenarios](docs/escenarios.md)
- [Resultados del proceso ETL](docs/resultados_etl.md)
- [Plan de validaciones](docs/validaciones.md)
- [Consultas SQL de validación](database/validaciones.sql)
- [Hallazgos y recomendaciones](docs/hallazgos.md)
- [Wireframe](docs/wireframe.svg)

## 13. Video demostrativo

**Pendiente de publicación:** agregar aquí el enlace público al video de demostración una vez grabado y subido.

## 14. Limitaciones

- Los resultados dependen de los datos de entrada guardados por el proceso ETL.
- Los escenarios son experimentos independientes y no series temporales.
- La modificación de precipitación en `CAMBIO_LLUVIA` es intencional y no representa un pronóstico real.
- El IPM es una regla didáctica definida para este trabajo y no un instrumento oficial de gestión de riesgos.
- Las recomendaciones deben interpretarse dentro del alcance y la calidad de las fuentes utilizadas.
