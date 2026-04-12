import streamlit as st

from agent.backup_exporter import export_cloud_backup
from agent.dashboard_service import DashboardService
from agent.learning import LearningAgent
from agent.memory import MemoryAgent
from config import DASHBOARD_REFRESH_SECONDS

st.set_page_config(page_title='Agentic Security Dashboard', layout='wide')
st.title('Agentic Security Dashboard')
st.caption(f'Refresco recomendado: cada {DASHBOARD_REFRESH_SECONDS} segundos')

service = DashboardService()
metrics = service.get_metrics()

c1, c2, c3, c4 = st.columns(4)
c1.metric('Total eventos', int(metrics['total_events']))
c2.metric('Total incidentes', int(metrics['total_incidents']))
c3.metric('Total alertas', int(metrics['total_alerts']))
c4.metric('Datos de aprendizaje', int(metrics['training_rows']))

st.subheader('Alertas recientes')
alerts_df = service.get_alerts_df()
if not alerts_df.empty:
    for _, row in alerts_df.head(10).iterrows():
        text = f"{row['timestamp']} | {row['username']} | {row['anomaly_type']} | {row['message']}"
        if row['risk'] == 'ALTO':
            st.error(text)
        elif row['risk'] == 'MEDIO':
            st.warning(text)
        else:
            st.info(text)
else:
    st.success('No hay alertas recientes.')

left, right = st.columns(2)
with left:
    st.subheader('Distribución de riesgo')
    risk_df = metrics['risk_distribution']
    if not risk_df.empty:
        st.bar_chart(risk_df.set_index('risk'))
    else:
        st.info('Aún no hay incidentes.')
with right:
    st.subheader('Eventos por estado')
    status_df = metrics['events_by_status']
    if not status_df.empty:
        st.bar_chart(status_df.set_index('status'))
    else:
        st.info('Aún no hay eventos.')

left2, right2 = st.columns(2)
with left2:
    st.subheader('Alertas por tipo')
    alert_type_df = metrics['alerts_by_type']
    if not alert_type_df.empty:
        st.dataframe(alert_type_df, use_container_width=True)
    else:
        st.info('Aún no hay alertas clasificadas.')
with right2:
    st.subheader('Usuarios con más eventos de riesgo')
    top_users_df = metrics['top_risky_users']
    if not top_users_df.empty:
        st.dataframe(top_users_df, use_container_width=True)
    else:
        st.info('Aún no hay usuarios con riesgo acumulado.')

st.subheader('Tabla de incidentes')
incidents_df = service.get_incidents_df()
if not incidents_df.empty:
    risk_filter = st.multiselect('Filtrar por riesgo', options=sorted(incidents_df['risk'].dropna().unique().tolist()))
    anomaly_filter = st.multiselect('Filtrar por tipo de anomalía', options=sorted(incidents_df['anomaly_type'].dropna().unique().tolist()))
    filtered_incidents = incidents_df.copy()
    if risk_filter:
        filtered_incidents = filtered_incidents[filtered_incidents['risk'].isin(risk_filter)]
    if anomaly_filter:
        filtered_incidents = filtered_incidents[filtered_incidents['anomaly_type'].isin(anomaly_filter)]
    st.dataframe(filtered_incidents, use_container_width=True)
else:
    st.info('No hay incidentes para mostrar.')

st.subheader('Historial de eventos procesados')
events_df = service.get_events_df()
if not events_df.empty:
    user_filter = st.text_input('Filtrar eventos por usuario')
    filtered_events = events_df.copy()
    if user_filter:
        filtered_events = filtered_events[filtered_events['username'].astype(str).str.contains(user_filter, case=False, na=False)]
    st.dataframe(filtered_events, use_container_width=True)
else:
    st.info('No hay eventos registrados todavía.')

st.subheader('Datos usados para aprendizaje')
training_df = service.get_training_df()
if not training_df.empty:
    st.dataframe(training_df, use_container_width=True)
else:
    st.info('Aún no hay datos de aprendizaje.')

st.subheader('Acciones')
col_a, col_b = st.columns(2)
with col_a:
    if st.button('Reentrenar modelo ahora'):
        learner = LearningAgent(MemoryAgent())
        ok, msg = learner.retrain_model()
        if ok:
            st.success(msg)
        else:
            st.warning(msg)
with col_b:
    if st.button('Exportar respaldo CSV desde la nube'):
        path = export_cloud_backup(limit=5000)
        st.success(f'Respaldo exportado en: {path}')
