# 🌍 Sismos significativos en el mundo (1965–2016) – Dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sismos-andres-galvan.streamlit.app)

**Dashboard publicado:** https://sismos-andres-galvan.streamlit.app

## Descripción del proyecto

Este proyecto convierte el análisis exploratorio de datos (EDA) de la Tarea 3 del curso *Programación para el Análisis de Datos* en un tablero interactivo publicado en internet. El objetivo es comunicar los resultados a personas que toman decisiones (directivos, planeadores, profesionales de gestión del riesgo) sin necesidad de conocimientos de estadística. El dashboard no es un análisis nuevo: usa los mismos datos y llega a las mismas conclusiones del EDA, pero los presenta de forma visual, filtrable y en lenguaje sencillo.

Se usó el catálogo **Significant Earthquakes, 1965–2016** del National Earthquake Information Center (NEIC) del Servicio Geológico de Estados Unidos (USGS), publicado en Kaggle. Contiene 23 412 sismos de magnitud 5.5 o mayor, con su fecha, ubicación, profundidad, magnitud, tipo de evento y estado de revisión. Se eligió porque los sismos son una amenaza directa para Colombia, ubicada sobre el Cinturón de Fuego del Pacífico, y porque el dataset permite estudiar dónde, con qué fuerza y a qué profundidad ocurren.

El tablero tiene filtros por tipo de evento, profundidad del foco, magnitud y años, y cuatro secciones: **Exploración de datos** (indicadores y tabla), **Visualizaciones** (mapa, proporción por profundidad, magnitud por profundidad y tendencia anual), **Validación estadística** (prueba t de Welch explicada en lenguaje claro) y **Hallazgos** (narrativa para audiencia no técnica).

## Captura de pantalla

![Dashboard funcionando](img/dashboard.png)

## Hallazgos principales

1. **8 de cada 10 sismos significativos son superficiales** (menos de 70 km), que son los que más sacuden la superficie.
2. **Los sismos se concentran en los bordes de las placas tectónicas**, en especial el Cinturón de Fuego del Pacífico; los sismos profundos solo aparecen en zonas de subducción.
3. **La profundidad no anticipa la magnitud**: las distribuciones de magnitud son casi iguales en las tres clases de profundidad.
4. **El aumento anual de sismos (≈ 450 por año en promedio) se da solo en los moderados (5.5–5.9)**, lo que refleja una mejor detección y no más actividad.
5. **Los registros automáticos tienen una magnitud media un poco mayor (6.01 frente a 5.87)**; la diferencia es estadísticamente significativa pero pequeña, y se explica por la época de los registros (catálogo histórico ISCGEM).

## Estructura del repositorio

```
├── app.py             # Código del dashboard (Streamlit)
├── database.csv       # Dataset (2.4 MB)
├── requirements.txt   # Librerías necesarias
├── img/dashboard.png  # Captura de pantalla
└── README.md
```

## Instalación y ejecución local

1. Instale Python 3.10 o superior.
2. Clone el repositorio:
   ```bash
   git clone https://github.com/jagalvanf-cloud/dashboard-sismos.git
   cd dashboard-sismos
   ```
3. (Opcional) Cree y active un entorno virtual:
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```
4. Instale las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecute la aplicación:
   ```bash
   streamlit run app.py
   ```
6. Abra http://localhost:8501 en el navegador.

## Fuente de datos

U.S. Geological Survey. (2017). *Significant earthquakes, 1965–2016* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/usgs/earthquake-database

## Autor

- **Estudiante:** Andres Galvan
- **Curso:** Programación para el Análisis de Datos (203008069) – Grupo 203008069_35
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** noviembre de 2026
