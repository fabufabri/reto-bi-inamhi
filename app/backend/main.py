import os
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://etl_user:etl_password_local@localhost:5433/etl_lluvias')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
app = FastAPI(title='INAMHI BI API', version='1.0.0', description='API analítica del reto ETL INAMHI + Open-Meteo')
app.add_middleware(CORSMiddleware, allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','), allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

BASE_PARAMS = {'corte_1': 10.0, 'corte_2': 30.0, 'corte_3': 60.0, 'ipm_media': 3, 'ipm_alta': 5, 'alerta_extrema_puntos': 4}


def query_rows(sql: str, params: dict = None):
    try:
        with engine.connect() as conn:
            return [dict(r._mapping) for r in conn.execute(text(sql), params or {}).fetchall()]
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail=f'No fue posible consultar PostgreSQL: {str(exc.orig)[:300]}')


def filters_sql(provincia: Optional[str], clasificacion: Optional[str], localidad: Optional[str]):
    clauses, params = [], {}
    if provincia:
        clauses.append('provincia = :provincia'); params['provincia'] = provincia
    if clasificacion:
        clauses.append('clasificacion = :clasificacion'); params['clasificacion'] = clasificacion.upper()
    if localidad:
        clauses.append('localidad_id = :localidad_id'); params['localidad_id'] = localidad
    return (' AND ' + ' AND '.join(clauses)) if clauses else '', params

@app.get('/api/health')
def health():
    rows = query_rows('SELECT current_database() AS database, current_timestamp AS server_time')
    return {'status':'ok', **rows[0]}

@app.get('/api/scenarios')
def scenarios():
    return query_rows('SELECT escenario_id, COUNT(*)::int AS localidades, MAX(fecha_evaluacion) AS fecha_evaluacion, MAX(ipm)::int AS ipm_max FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY CASE escenario_id WHEN \'BASE\' THEN 1 WHEN \'CAMBIO_LLUVIA\' THEN 2 WHEN \'DUPLICADO_HTML\' THEN 3 ELSE 4 END, escenario_id')

@app.get('/api/filters')
def filters():
    return {'provincias':[r['provincia'] for r in query_rows('SELECT DISTINCT provincia FROM fact_prioridad_lluvias ORDER BY provincia')], 'clasificaciones':['ALTA','MEDIA','BAJA'], 'localidades':query_rows('SELECT DISTINCT localidad_id, localidad FROM fact_prioridad_lluvias ORDER BY localidad')}

@app.get('/api/dashboard')
def dashboard(escenario: str = 'BASE', provincia: Optional[str] = None, clasificacion: Optional[str] = None, localidad: Optional[str] = None):
    where, params = filters_sql(provincia, clasificacion, localidad); params['escenario'] = escenario
    kpis = query_rows(f'''SELECT COUNT(*)::int AS localidades_evaluadas, COUNT(*) FILTER (WHERE clasificacion='ALTA')::int AS prioridad_alta, COUNT(*) FILTER (WHERE clasificacion IN ('ALTA','MEDIA'))::int AS prioridad_media_alta, ROUND(AVG(lluvia_24h_mm)::numeric,2) AS lluvia_promedio_mm, ROUND(AVG(ipm)::numeric,2) AS ipm_promedio, ROUND(MAX(lluvia_24h_mm)::numeric,2) AS lluvia_maxima_mm, MAX(fecha_evaluacion) AS fecha_evaluacion FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where}''', params)
    ranking = query_rows(f'''SELECT localidad_id, localidad, provincia, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} ORDER BY posicion''', params)
    classes = query_rows(f'''SELECT clasificacion, COUNT(*)::int AS total FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} GROUP BY clasificacion ORDER BY CASE clasificacion WHEN 'ALTA' THEN 1 WHEN 'MEDIA' THEN 2 ELSE 3 END''', params)
    provinces = query_rows(f'''SELECT provincia, ROUND(AVG(lluvia_24h_mm)::numeric,2) AS lluvia_promedio, MAX(ipm)::int AS ipm_maximo, COUNT(*)::int AS localidades FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} GROUP BY provincia ORDER BY lluvia_promedio DESC''', params)
    return {'scenario':escenario, 'updated_at':datetime.now(timezone.utc).isoformat(), 'kpis':kpis[0], 'ranking':ranking, 'classification':classes, 'provinces':provinces}

@app.get('/api/compare')
def compare():
    return query_rows('''SELECT b.localidad_id, b.localidad, b.provincia, b.lluvia_24h_mm AS lluvia_base, c.lluvia_24h_mm AS lluvia_cambio, b.ipm AS ipm_base, c.ipm AS ipm_cambio, b.clasificacion AS clase_base, c.clasificacion AS clase_cambio, b.posicion AS posicion_base, c.posicion AS posicion_cambio, d.ipm AS ipm_duplicado, d.posicion AS posicion_duplicado, CASE WHEN b.ipm=d.ipm AND b.posicion=d.posicion AND b.clasificacion=d.clasificacion THEN 'SIN_CAMBIO' ELSE 'DIFERENCIA' END AS resultado_duplicado, CASE WHEN b.posicion<=5 AND c.posicion>5 THEN 'SALE_DEL_TOP' WHEN b.posicion>5 AND c.posicion<=5 THEN 'ENTRA_AL_TOP' WHEN b.posicion<>c.posicion THEN 'CAMBIA_POSICION' WHEN b.ipm<>c.ipm THEN 'CAMBIA_IPM' ELSE 'SIN_CAMBIO' END AS efecto_cambio FROM fact_prioridad_lluvias b JOIN fact_prioridad_lluvias c USING(localidad_id) JOIN fact_prioridad_lluvias d USING(localidad_id) WHERE b.escenario_id='BASE' AND c.escenario_id='CAMBIO_LLUVIA' AND d.escenario_id='DUPLICADO_HTML' ORDER BY c.posicion''')

@app.post('/api/simulate')
def simulate(payload: dict):
    scenario = payload.get('escenario', 'BASE')
    c1, c2, c3 = [float(payload.get(k, BASE_PARAMS[k])) for k in ('corte_1','corte_2','corte_3')]
    ipm_media = int(payload.get('ipm_media', BASE_PARAMS['ipm_media']))
    ipm_alta = int(payload.get('ipm_alta', BASE_PARAMS['ipm_alta']))
    extreme = int(payload.get('alerta_extrema_puntos', BASE_PARAMS['alerta_extrema_puntos']))
    if not (0 < c1 < c2 < c3) or not (1 <= ipm_media < ipm_alta <= 10) or not (1 <= extreme <= 7):
        raise HTTPException(422, 'Parámetros inválidos: exige 0<corte_1<corte_2<corte_3, umbrales IPM crecientes y puntos de alerta entre 1 y 7.')
    rows = query_rows('SELECT localidad_id, localidad, provincia, lluvia_24h_mm, pts_alerta, ipm, clasificacion, posicion FROM fact_prioridad_lluvias WHERE escenario_id=:s ORDER BY posicion', {'s':scenario})
    if not rows: raise HTTPException(404, f'No existen datos para el escenario {scenario}. Ejecuta primero el notebook ETL.')
    original = []
    simulated = []
    for r in rows:
        original.append(r)
        rain = float(r['lluvia_24h_mm'] or 0)
        p_rain = 0 if rain <= c1 else 1 if rain <= c2 else 2 if rain <= c3 else 3
        alert = int(r['pts_alerta'] or 0)
        # Mantiene los niveles menores/moderados/severos y permite parametrizar la contribución extrema.
        if alert >= 4: alert = extreme
        ipm = p_rain + alert
        cls = 'ALTA' if ipm >= ipm_alta else 'MEDIA' if ipm >= ipm_media else 'BAJA'
        simulated.append({**r, 'pts_lluvia_simulado':p_rain, 'pts_alerta_simulado':alert, 'ipm_simulado':ipm, 'clasificacion_simulada':cls})
    simulated.sort(key=lambda x:(-x['ipm_simulado'],-float(x['lluvia_24h_mm'] or 0),x['localidad_id']))
    for i,r in enumerate(simulated,1): r['posicion_simulada']=i
    by_id={r['localidad_id']:r for r in simulated}
    original_top={r['localidad_id'] for r in sorted(original,key=lambda x:x['posicion'])[:5]}
    simulated_top={r['localidad_id'] for r in simulated[:5]}
    for r in simulated:
        r['efecto_top']='ENTRA_AL_TOP' if r['localidad_id'] in simulated_top-original_top else 'SALE_DEL_TOP' if r['localidad_id'] in original_top-simulated_top else 'SE_MANTIENE' if r['localidad_id'] in original_top else 'FUERA_DEL_TOP'
    return {'scenario':scenario,'parameters':{'corte_1':c1,'corte_2':c2,'corte_3':c3,'ipm_media':ipm_media,'ipm_alta':ipm_alta,'alerta_extrema_puntos':extreme},'original_count':len(original_top),'simulated_count':len(simulated_top),'changed_count':sum(a['ipm']!=by_id[a['localidad_id']]['ipm_simulado'] or a['clasificacion']!=by_id[a['localidad_id']]['clasificacion_simulada'] for a in original),'rows':simulated}

@app.get('/api/validation')
def validation():
    return query_rows('''SELECT escenario_id, COUNT(*)::int AS filas, COUNT(DISTINCT localidad_id)::int AS localidades_unicas, COUNT(*) FILTER (WHERE clasificacion='ALTA')::int AS alta, COUNT(*) FILTER (WHERE clasificacion='MEDIA')::int AS media, COUNT(*) FILTER (WHERE clasificacion='BAJA')::int AS baja, MIN(posicion)::int AS posicion_minima, MAX(posicion)::int AS posicion_maxima FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY escenario_id''')
