# Proyecto Agentic actualizado

## Qué cambió

- ahora lee eventos desde PostgreSQL en la nube usando `DATABASE_URL`;
- ya no depende de `log_eventos.csv` como fuente principal;
- puede analizar con:
  - `randomforest`
  - `gemini`
  - `llama_compatible`
- rota múltiples API keys para Gemini y para el endpoint Llama-compatible;
- exporta CSV solo como respaldo;
- mantiene dashboard Streamlit, Telegram, historial y aprendizaje incremental.

## Instalación

```bash
python -m venv venv
venv\Scriptsctivate
pip install -r requirements.txt
python train_model.py
```

## Configuración

1. Copia `.env.example` a `.env`.
2. Completa `DATABASE_URL`.
3. Elige motor con `ENGINE`:
   - `randomforest`
   - `gemini`
   - `llama_compatible`
4. Si usarás Gemini, llena `GEMINI_API_KEYS` separadas por coma.
5. Si usarás Llama-compatible, configura:
   - `LLAMA_BASE_URL`
   - `LLAMA_MODEL`
   - `LLAMA_API_KEYS`

## Ejecución del agente

```bash
python main.py
```

## Dashboard

```bash
streamlit run dashboard.py
```

Abre:

```text
http://localhost:8501
```

## Cómo probar

1. Ejecuta la web.
2. Haz varios logins correctos e incorrectos.
3. Verifica que `public.login_events` crezca.
4. Ejecuta el Agentic.
5. Revisa consola, dashboard, SQLite local y Telegram.

## Rotación de keys

- Gemini: usa `GEMINI_API_KEYS=key1,key2,key3`
- Llama-compatible: usa `LLAMA_API_KEYS=key1,key2,key3`

Si una petición falla o se agota cuota, el agente intenta con la siguiente clave configurada.
