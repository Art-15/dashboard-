# Dashboard Financiero - República Dominicana

Dashboard interactivo en Streamlit para analizar:

- Préstamo hipotecario y tabla de amortización (240 meses).
- Tarjetas de crédito: tasas, comisiones y costo de avances de efectivo.
- Deuda pública: letras, notas y bonos, con rendimientos de referencia.
- Descarga de la tabla de amortización en CSV o Excel.

> Herramienta educativa de análisis. No es una oferta financiera.

## Archivos

- `dashboard.py`: aplicación principal de Streamlit.
- `finanzas_rd.py`: cálculos, tasas y datos financieros.
- `requirements.txt`: dependencias del proyecto.

## Ejecutar en local

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Publicar en Streamlit Community Cloud

1. Entra a https://share.streamlit.io y conecta tu cuenta de GitHub.
2. Selecciona **New app**.
3. Elige el repositorio `Art-15/dashboard-`, la rama `main` y el archivo `dashboard.py`.
4. Pulsa **Deploy**.

No se necesitan secretos ni variables de entorno.
