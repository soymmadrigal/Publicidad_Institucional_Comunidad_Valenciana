# Publicidad Institucional (Comunitat Valenciana) · Transparencia

Aplicación en **Streamlit** para explorar y visualizar inversión en **publicidad institucional** (datos públicos) con filtros, KPIs, gráficos y descargas en CSV.

## Qué incluye
- Filtros por **Año**, **Tipo de Organismo**, **Entidad**, **Tipo de medio**, **Medio de comunicación** y rango de importe.
- KPIs: gasto total, media, nº de medios, nº de registros y concentración del top medio.
- Gráficos (Plotly):
  - Gasto por tipo de medio
  - Top 10 medios
  - Top 15 entidades
  - Evolución anual nominal vs real (ajuste IPC aproximado)
- Descargas:
  - Datos filtrados
  - Ranking de medios
  - Ranking de entidades
- Tabla final con importes formateados.

## Estructura del repo

.
├─ Valenciaapp.py
├─ publicidad-institucional-valencia.parquet
├─ requirements.txt
└─ README.md


## Requisitos
- Python 3.10+ recomendado
- Dependencias en `requirements.txt`

## Ejecutar en local

1) Crear y activar entorno virtual (opcional pero recomendado):
```bash
python -m venv .venv
# Windows:
# .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

Instalar dependencias:

pip install -r requirements.txt

Lanzar la app:

streamlit run Valenciaapp.py

Abrirá el navegador con la aplicación.