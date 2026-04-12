# Proyecto Agentic actualizado con correlación inteligente

## Qué cambió en esta versión

El agente ya no notifica por cualquier evento aislado. Ahora aplica una **política de correlación** para reducir falsos positivos y alertar solo cuando el contexto realmente lo justifica.

### Nuevas capacidades

- correlación por **mismo usuario + misma IP + mismo dispositivo**;
- umbral configurable para alertar cuando una anomalía se repite N veces;
- detección de **fallo en dispositivo no reconocido** para usuarios conocidos;
- detección de **fallo o éxito desde IP no habitual**;
- detección de una **misma IP atacando múltiples usuarios**;
- detección de **éxito después de varios fallos previos**;
- suppressión de alertas duplicadas por **cooldown**;
- aprendizaje incremental usando histórico y reentrenamiento del RandomForest.

## Nuevas clases

- `agent/behavior_repository.py`
  - consulta el histórico local para saber si una IP o dispositivo ya es normal para el usuario;
  - calcula contadores de fallos por ventana temporal.

- `agent/notification_policy.py`
  - decide si se debe notificar o no;
  - clasifica el tipo de anomalía (`anomaly_type`);
  - aplica umbrales por contexto real.

## Archivos modificados

- `config.py`
  - nuevos parámetros de correlación y umbrales.
- `agent/features.py`
  - nuevas features basadas en comportamiento histórico.
- `agent/memory.py`
  - guarda `anomaly_type`, `policy_reason`, conocimiento de IP/dispositivo y contadores.
- `agent/alert_repository.py`
  - guarda también `anomaly_type`.
- `agent/orchestrator.py`
  - ahora combina ML/LLM + política de notificación.
- `train_model.py`
  - genera un modelo inicial más alineado con casos reales.
- `dashboard.py` y `agent/dashboard_service.py`
  - agregan visualización por tipo de alerta y usuarios con más riesgo.

## Parámetros importantes en `.env`

- `REPEAT_FAIL_SAME_CONTEXT_THRESHOLD`
- `REPEAT_FAIL_SAME_USER_THRESHOLD`
- `NEW_DEVICE_FAIL_THRESHOLD`
- `UNUSUAL_IP_FAIL_THRESHOLD`
- `MULTIUSER_ATTACK_USER_THRESHOLD`
- `MULTIUSER_ATTACK_FAIL_THRESHOLD`
- `SUCCESS_AFTER_FAILS_THRESHOLD`
- `ALERT_COOLDOWN_MINUTES`
- `NEW_DEVICE_SUCCESS_ALERT`
- `UNUSUAL_IP_SUCCESS_ALERT`
- `OFFHOURS_SUCCESS_ALERT`

## Lógica recomendada por defecto

- **no alertar** por 1 fallo aislado;
- **sí alertar** por varios fallos repetidos del mismo contexto;
- **sí alertar** si el fallo ocurre en un dispositivo nuevo para un usuario conocido;
- **sí alertar** si la IP es inusual y además hay fallos o fuera de horario;
- **sí alertar** si una IP falla contra varios usuarios;
- **sí alertar** si hay acceso exitoso luego de varios fallos previos.

## Ejecución

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
python main.py
```

Dashboard:

```bash
streamlit run dashboard.py
```
