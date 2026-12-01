# INAMHI BI – Reto del ETL al dashboard decisional

Aplicación web de inteligencia de negocios que transforma los datos integrados de **INAMHI (HTML)** y **Open-Meteo (JSON)** en indicadores, visualizaciones, comparación de escenarios y simulaciones para apoyar la priorización académica de localidades de Ecuador ante lluvias previstas para las próximas 24 horas.

> **Alcance y advertencia:** el Índice de Prioridad de Monitoreo (IPM) es una regla académica y experimental. No constituye una alerta oficial, no predice inundaciones y no reemplaza los avisos de INAMHI ni las indicaciones de las autoridades.

---

## 1. Problema de negocio

La información meteorológica procedente de distintas fuentes requiere integración y análisis para facilitar su interpretación. Este proyecto integra información de INAMHI y Open-Meteo mediante un proceso ETL y la presenta en una aplicación web para explorar localidades, comparar escenarios y evaluar cómo cambian las prioridades cuando se modifican los parámetros de decisión.

**Audiencia:** usuarios académicos y analistas que necesitan explorar los resultados del proceso ETL.

**Objetivo:** identificar localidades con mayor prioridad relativa de monitoreo según la regla IPM definida para el proyecto.

**Pregunta de negocio:**

¿Qué localidades de Ecuador debemos priorizar para monitoreo de lluvias en las próximas 24 horas?

## 2. Tecnologías

- **ETL:** Python y Jupyter Notebook.
- **Fuentes:** páginas HTML de INAMHI y respuestas JSON de Open-Meteo.
- **Frontend:** React, Vite, Recharts y Lucide.
- **Backend:** Python, FastAPI, SQLAlchemy y psycopg.
- **Base de datos:** PostgreSQL 16.
- **Contenedores:** Docker y Docker Compose.
- **Control de versiones:** Git y GitHub.

## 3. Arquitectura

```text
INAMHI (HTML) ─┐
               ├─> ETL Python / Jupyter ─> PostgreSQL
Open-Meteo ────┘                              │
                                             ▼
React + Recharts <── HTTP / API ── FastAPI + SQLAlchemy
```

La tabla analítica utilizada por el dashboard es `fact_prioridad_lluvias`. Su granularidad es una fila por localidad y escenario.

La aplicación está dividida en tres componentes:

1. **Frontend:** permite visualizar indicadores, gráficos, filtros, escenarios y simulaciones.
2. **Backend:** procesa las solicitudes, consulta PostgreSQL y entrega los resultados mediante una API.
3. **Base de datos:** almacena los resultados analíticos del proceso ETL y los escenarios.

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
├── docker-compose.standalone.yml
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

### Resultados de validación

| Escenario | Registros | IPM máximo |
|---|---:|---:|
| BASE | 12 | 6 |
| CAMBIO_LLUVIA | 12 | 7 |
| DUPLICADO_HTML | 12 | 6 |
| **Total** | **36** | |

Los resultados fueron comprobados mediante consultas SQL y la API del proyecto.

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

Para ejecutar el proyecto se necesita:

- Windows, Linux o macOS.
- Docker Desktop o Docker Engine.
- Docker Compose.
- Git para clonar el repositorio.

No es necesario instalar manualmente Python, Node.js o PostgreSQL para ejecutar la versión independiente, ya que los servicios se ejecutan mediante contenedores Docker.

## 8. Configuración y ejecución con Docker

El proyecto ofrece dos formas de ejecución:

- **Modo independiente:** recomendado para clonar y ejecutar el repositorio sin depender del proyecto ETL original.
- **Modo de integración:** utiliza la infraestructura ETL existente y su base de datos PostgreSQL.

### 8.1 Modo independiente (recomendado)

Este modo crea automáticamente los tres servicios necesarios:

- PostgreSQL 16.
- Backend FastAPI.
- Frontend React servido mediante Nginx.

También inicializa la base de datos con los scripts SQL incluidos en el repositorio.

#### Paso 1. Clonar el repositorio

```powershell
git clone https://github.com/fabufabri/reto-bi-inamhi.git
cd reto-bi-inamhi
```

#### Paso 2. Iniciar los servicios

Desde la carpeta raíz del proyecto, ejecutar:

```powershell
docker compose -f docker-compose.standalone.yml up --build -d
```

Docker construirá las imágenes, creará la red interna, inicializará PostgreSQL y levantará el frontend y backend.

#### Paso 3. Verificar los contenedores

```powershell
docker compose -f docker-compose.standalone.yml ps
```

Los tres servicios deben aparecer activos. El servicio de PostgreSQL debe alcanzar el estado `healthy`.

#### Paso 4. Acceder a la aplicación

| Servicio | Dirección |
|---|---|
| Dashboard BI | http://localhost:8082 |
| API FastAPI | http://localhost:8002 |
| Documentación de la API | http://localhost:8002/docs |
| Verificación de conexión | http://localhost:8002/api/health |
| PostgreSQL | localhost:5434 |

#### Paso 5. Verificar los escenarios

Ejecutar la siguiente consulta:

```powershell
docker compose -f docker-compose.standalone.yml exec bi_db psql -U etl_user -d etl_lluvias -c "SELECT escenario_id, COUNT(*) AS total_registros, MAX(ipm) AS ipm_maximo FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY escenario_id;"
```

El resultado esperado es:

| Escenario | Registros | IPM máximo |
|---|---:|---:|
| BASE | 12 | 6 |
| CAMBIO_LLUVIA | 12 | 7 |
| DUPLICADO_HTML | 12 | 6 |

También se puede verificar el estado de la API:

```powershell
Invoke-RestMethod http://localhost:8002/api/health
```

#### Detener el proyecto independiente

```powershell
docker compose -f docker-compose.standalone.yml down
```

Este comando detiene y elimina los contenedores, pero conserva los datos almacenados en el volumen de PostgreSQL.

**Importante:** no utilizar `-v` al detener los servicios si se desea conservar la base de datos. El comando `docker compose down -v` elimina también el volumen y sus datos.

### 8.2 Modo de integración con el ETL original

El archivo `docker-compose.yml` está configurado para integrarse con la infraestructura ETL existente.

Utiliza:

- La red Docker externa `proyecto_etl_default`.
- El contenedor PostgreSQL `etl_lluvias_db`.
- La base de datos `etl_lluvias`.

Por tanto, esta configuración requiere que el proyecto ETL original esté levantado previamente y que la red y el contenedor PostgreSQL estén disponibles.

En el equipo donde se desarrolló, PostgreSQL se encuentra expuesto en el puerto `5433`.

#### Configurar credenciales

Crear un archivo `.env` en la raíz a partir de `.env.example` y configurar `POSTGRES_PASSWORD` con la contraseña correspondiente al contenedor PostgreSQL existente.

No publicar el archivo `.env`. Se encuentra excluido mediante `.gitignore`.

#### Levantar el dashboard integrado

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

#### Detener solamente el dashboard integrado

```powershell
docker compose -p inamhi_bi down
```

Este comando corresponde al proyecto Compose `inamhi_bi`. No ejecutar `docker compose down` desde la carpeta del ETL si se desea conservar sus servicios activos.

## 9. Inicialización o restauración de PostgreSQL

Los scripts incluidos permiten reconstruir la tabla analítica en una base PostgreSQL compatible.

- `database/schema.sql`: contiene la definición de la estructura.
- `database/datos.sql`: contiene los registros exportados para los escenarios.
- `database/validaciones.sql`: incluye consultas de comprobación.

### Inicialización automática

En el modo independiente, los archivos `schema.sql` y `datos.sql` se ejecutan automáticamente al crear por primera vez el volumen de PostgreSQL.

Si el volumen ya existe, PostgreSQL no vuelve a ejecutar automáticamente los scripts de inicialización.

### Inicialización manual

En una instalación donde PostgreSQL ya está creado, se pueden ejecutar los scripts en este orden, sustituyendo los valores de conexión según corresponda:

```bash
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/schema.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/datos.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/validaciones.sql
```

Los comandos anteriores presuponen que PostgreSQL ya está creado, accesible y que el usuario tiene permisos.

### Regenerar los resultados desde el ETL

Para regenerar los resultados desde el proceso ETL, abre `Proyecto_ETL_INAMHI.ipynb` en Jupyter y ejecuta las celdas en orden.

**Atención:** el notebook recrea la tabla `fact_prioridad_lluvias`; no lo ejecutes durante una demostración o consulta que dependa de esa tabla.

## 10. API

La aplicación dispone de los siguientes endpoints:

| Método | Ruta | Función |
|---|---|---|
| GET | `/api/health` | Verifica conectividad con PostgreSQL. |
| GET | `/api/scenarios` | Lista los escenarios cargados. |
| GET | `/api/filters` | Devuelve valores disponibles para filtros. |
| GET | `/api/dashboard` | Devuelve KPI, ranking y agregaciones. |
| GET | `/api/compare` | Compara los escenarios. |
| POST | `/api/simulate` | Ejecuta una simulación en memoria. |
| GET | `/api/validation` | Devuelve un resumen de control por escenario. |

Documentación interactiva:

- Modo independiente: http://localhost:8002/docs
- Modo de integración: http://localhost:8001/docs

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

## 13. Repositorio de GitHub

Código fuente y documentación:

https://github.com/fabufabri/reto-bi-inamhi

El repositorio es público y contiene el código de la aplicación, scripts SQL, archivos de configuración, documentación y evidencias del proyecto.

## 14. Video demostrativo

**Pendiente de publicación:** agregar aquí el enlace público al video de demostración una vez grabado y subido.

El video deberá mostrar el funcionamiento del dashboard, los filtros, la comparación de escenarios, el simulador y los principales resultados analíticos.

## 15. Limitaciones

- Los resultados dependen de los datos de entrada guardados por el proceso ETL.
- Los escenarios son experimentos independientes y no series temporales.
- La modificación de precipitación en `CAMBIO_LLUVIA` es intencional y no representa un pronóstico real.
- El IPM es una regla didáctica definida para este trabajo y no un instrumento oficial de gestión de riesgos.
- Las recomendaciones deben interpretarse dentro del alcance y la calidad de las fuentes utilizadas.

---

**INAMHI BI – Reto del ETL al dashboard decisional**

**DATO → SEÑAL → EXPLICACIÓN → ACCIÓN**

Un dashboard no es una colección de gráficos. Es una herramienta para comprender la información y tomar mejores decisiones.
