"""
Dashboard – Sismos significativos en el mundo (1965–2016)
Tarea 4 · Programación para el Análisis de Datos (203008069) · UNAD
Autor: Andres Galvan · Grupo 203008069_35

Extensión comunicativa del EDA de la Tarea 3 (mismo dataset, mismas conclusiones),
dirigida a una audiencia no técnica.
Ejecutar localmente:  streamlit run app.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ------------------------------------------------------------------
# Configuración general
# ------------------------------------------------------------------
st.set_page_config(page_title="Sismos significativos 1965–2016", page_icon="🌍", layout="wide")
sns.set_theme(style="whitegrid")

CLASES_PROF = ["Superficial (<70 km)", "Intermedio (70–300 km)", "Profundo (>300 km)"]
CLASES_MAG = ["Moderado-fuerte (5.5–5.9)", "Fuerte (6–6.9)", "Mayor (7–7.9)", "Gran sismo (≥8)"]
COLORES_PROF = {CLASES_PROF[0]: "#E8833A", CLASES_PROF[1]: "#3A9E6F", CLASES_PROF[2]: "#3A6FB0"}
TIPOS_ES = {"Earthquake": "Terremoto", "Nuclear Explosion": "Explosión nuclear",
            "Explosion": "Explosión", "Rock Burst": "Estallido de roca"}
ESTADO_ES = {"Reviewed": "Revisado por un sismólogo", "Automatic": "Registro automático"}
VARIABLES = {"Magnitud": "Magnitude", "Profundidad (km)": "Depth"}


# ------------------------------------------------------------------
# Carga y preparación de datos (se ejecuta una sola vez gracias a la caché)
# ------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: str = "database.csv") -> pd.DataFrame:
    cols = ["Date", "Latitude", "Longitude", "Type", "Depth", "Magnitude",
            "Magnitude Type", "Status", "Source", "ID"]
    df = pd.read_csv(ruta, usecols=cols)
    # 3 registros traen la fecha en formato ISO; se corrigen igual que en la Tarea 3
    df["Fecha"] = pd.to_datetime(df["Date"], format="%m/%d/%Y", errors="coerce")
    mal = df["Fecha"].isna()
    df.loc[mal, "Fecha"] = pd.to_datetime(df.loc[mal, "Date"].str[:10])
    df["Año"] = df["Fecha"].dt.year.astype(int)
    df["Clase_Profundidad"] = pd.cut(df["Depth"], [-10, 70, 300, 800], labels=CLASES_PROF)
    df["Clase_Magnitud"] = pd.cut(df["Magnitude"], [5.49, 5.99, 6.99, 7.99, 10], labels=CLASES_MAG)
    df["Tipo"] = df["Type"].map(TIPOS_ES)
    df["Estado"] = df["Status"].map(ESTADO_ES)
    return df.drop(columns=["Date"])


df = cargar_datos()

# ------------------------------------------------------------------
# Sidebar – filtros
# ------------------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filtros")
    st.caption("Todos los indicadores y gráficos de las tres primeras pestañas se actualizan con estos filtros.")

    tipos = st.multiselect("Tipo de evento", options=list(TIPOS_ES.values()),
                           default=list(TIPOS_ES.values()),
                           help="El catálogo incluye 180 explosiones; puede dejarlas fuera para ver solo terremotos.")
    clases = st.multiselect("Profundidad del foco", options=CLASES_PROF, default=CLASES_PROF,
                            help="Superficial: menos de 70 km bajo tierra. Profundo: más de 300 km.")
    rango_mag = st.slider("Magnitud", min_value=5.5, max_value=9.1, value=(5.5, 9.1), step=0.1,
                          help="Escala de magnitud: cada punto más equivale a unas 32 veces más energía.")
    rango_anios = st.slider("Años", min_value=1965, max_value=2016, value=(1965, 2016), step=1)
    var_label = st.selectbox("Variable para los indicadores", options=list(VARIABLES.keys()))
    st.divider()
    st.caption("Fuente: USGS – National Earthquake Information Center, vía Kaggle.")

mask = (df["Tipo"].isin(tipos) & df["Clase_Profundidad"].isin(clases)
        & df["Magnitude"].between(*rango_mag) & df["Año"].between(*rango_anios))
dff = df[mask]

# ------------------------------------------------------------------
# Encabezado
# ------------------------------------------------------------------
st.title("🌍 Sismos significativos en el mundo, 1965–2016")
st.markdown(
    "¿Dónde, con qué fuerza y a qué profundidad tiembla en el planeta? Este tablero resume "
    "**52 años de sismos de magnitud 5.5 o mayor** registrados por el Servicio Geológico de "
    "Estados Unidos (USGS). Use los filtros de la izquierda para explorar los datos."
)
st.caption(f"Mostrando **{len(dff):,}** de {len(df):,} sismos · años {rango_anios[0]}–{rango_anios[1]} · "
           f"magnitud {rango_mag[0]}–{rango_mag[1]}".replace(",", "."))

if dff.empty:
    st.warning("Ningún sismo cumple los filtros seleccionados. Amplíe los rangos o agregue categorías.")
    st.stop()


# ------------------------------------------------------------------
# Funciones de gráficos (mismos gráficos de la Tarea 3, Parte 3)
# ------------------------------------------------------------------
def grafico_mapa(data, titulo):
    fig, ax = plt.subplots(figsize=(12, 5.5))
    d = (data.sort_values("Magnitude")
         .assign(Profundidad=lambda x: x["Clase_Profundidad"].astype(str))
         .rename(columns={"Magnitude": "Magnitud"}))
    sns.scatterplot(data=d, x="Longitude", y="Latitude",
                    hue="Profundidad", hue_order=[c for c in CLASES_PROF if c in set(d["Profundidad"])],
                    palette=COLORES_PROF, size="Magnitud", sizes=(4, 250), alpha=0.55, edgecolor=None, ax=ax)
    for _, f in data[data["Magnitude"] >= 8.8].iterrows():
        ax.annotate(f"M{f['Magnitude']} ({f['Año']})", (f["Longitude"], f["Latitude"]),
                    fontsize=8, xytext=(5, 5), textcoords="offset points")
    ax.set(xlim=(-180, 180), ylim=(-90, 90), xlabel="Longitud (°)", ylabel="Latitud (°)")
    ax.set_title(titulo, fontweight="bold")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)
    fig.tight_layout()
    return fig


def grafico_torta(data):
    cnt = data["Clase_Profundidad"].value_counts().reindex(CLASES_PROF).dropna()
    cnt = cnt[cnt > 0]
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.pie(cnt, labels=cnt.index, autopct="%1.1f%%", startangle=90,
           colors=[COLORES_PROF[c] for c in cnt.index], wedgeprops={"edgecolor": "white"},
           textprops={"fontsize": 9})
    ax.set_title("Proporción de sismos según la profundidad", fontweight="bold")
    fig.tight_layout()
    return fig


def grafico_violin(data):
    d = data.assign(Clase=data["Clase_Profundidad"].astype(str))  # texto: evita que seaborn cruce colores
    orden = [c for c in CLASES_PROF if c in set(d["Clase"])]
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    sns.violinplot(data=d, x="Clase", y="Magnitude", order=orden, hue="Clase",
                   hue_order=orden, palette=COLORES_PROF, inner="quartile", cut=0, legend=False, ax=ax)
    ax.set(xlabel="Profundidad del foco", ylabel="Magnitud")
    ax.set_title("Magnitud según la profundidad", fontweight="bold")
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return fig


def grafico_tendencia(data):
    serie = (data.groupby(["Año", "Clase_Magnitud"], observed=True).size()
             .unstack().reindex(columns=CLASES_MAG).dropna(axis=1, how="all").fillna(0))
    fig, ax = plt.subplots(figsize=(12, 4.8))
    serie.plot(ax=ax, marker="o", ms=3)
    for anio, ev in [(2004, "Sumatra M9.1"), (2011, "Japón M9.1")]:
        if serie.index.min() <= anio <= serie.index.max():
            ax.axvline(anio, color="gray", ls=":")
            ax.text(anio + 0.3, ax.get_ylim()[1] * 0.92, ev, fontsize=8)
    ax.set(xlabel="Año", ylabel="Número de sismos")
    ax.set_title("Número de sismos por año según su magnitud", fontweight="bold")
    ax.legend(title="Clase de magnitud", fontsize=8)
    fig.tight_layout()
    return fig


def mostrar(fig):
    st.pyplot(fig)
    plt.close(fig)  # libera memoria en cada recarga


# ------------------------------------------------------------------
# Pestañas
# ------------------------------------------------------------------
tab_exp, tab_vis, tab_est, tab_hall = st.tabs(
    ["📊 Exploración de datos", "📈 Visualizaciones", "🧪 Validación estadística", "💡 Hallazgos"])

# ---------------- Exploración de datos ----------------
with tab_exp:
    st.subheader("Indicadores clave")
    col = VARIABLES[var_label]
    serie_var = dff[col]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sismos en la selección", f"{len(dff):,}".replace(",", "."),
              delta=f"{len(dff) / len(df):.0%} del total", delta_color="off")
    c2.metric(f"{var_label} – promedio (media)", f"{serie_var.mean():.2f}")
    c3.metric(f"{var_label} – desviación estándar", f"{serie_var.std():.2f}" if len(dff) > 1 else "—",
              help="Indica qué tan dispersos están los valores alrededor del promedio.")
    c4.metric(f"{var_label} – valor típico (mediana)", f"{serie_var.median():.2f}",
              help="La mitad de los sismos está por debajo de este valor.")
    if col == "Depth":
        st.caption("La profundidad promedio es mucho mayor que la mediana porque unos pocos sismos muy "
                   "profundos (hasta 700 km) elevan el promedio; la mayoría ocurre a menos de 55 km.")

    st.subheader("Tabla de datos filtrados")
    tabla = (dff[["Fecha", "Latitude", "Longitude", "Depth", "Magnitude", "Magnitude Type",
                  "Tipo", "Clase_Profundidad", "Clase_Magnitud", "Estado"]]
             .rename(columns={"Latitude": "Latitud", "Longitude": "Longitud", "Depth": "Profundidad (km)",
                              "Magnitude": "Magnitud", "Magnitude Type": "Escala de magnitud",
                              "Clase_Profundidad": "Profundidad del foco", "Clase_Magnitud": "Clase de magnitud"})
             .sort_values("Magnitud", ascending=False))
    st.dataframe(tabla, hide_index=True, height=380,
                 column_config={"Fecha": st.column_config.DateColumn("Fecha", format="YYYY-MM-DD")})
    st.download_button("⬇️ Descargar selección (CSV)", tabla.to_csv(index=False).encode("utf-8"),
                       file_name="sismos_filtrados.csv", mime="text/csv")

# ---------------- Visualizaciones ----------------
with tab_vis:
    st.subheader("¿Dónde ocurren los sismos?")
    mostrar(grafico_mapa(dff, "Ubicación de los sismos: color = profundidad, tamaño = magnitud"))
    st.caption("Cómo leerlo: cada punto es un sismo. Los puntos dibujan los bordes de las placas tectónicas, "
               "en especial el Cinturón de Fuego del Pacífico. Los sismos profundos (azul) solo aparecen "
               "donde una placa se hunde bajo otra (Tonga–Fiyi, Japón, Sudamérica).")

    a, b = st.columns(2)
    with a:
        mostrar(grafico_torta(dff))
        st.caption("Cerca de 8 de cada 10 sismos significativos ocurren a menos de 70 km de profundidad.")
    with b:
        mostrar(grafico_violin(dff))
        st.caption("Cómo leerlo: cuanto más ancha la figura, más sismos con esa magnitud. Las tres formas son "
                   "casi iguales: la profundidad no anticipa qué tan fuerte será un sismo.")

    st.subheader("¿Cómo ha cambiado con el tiempo?")
    mostrar(grafico_tendencia(dff))
    st.caption("El aumento en el número de sismos se da casi solo en los moderados (5.5–5.9), lo que apunta a "
               "que hoy se detectan mejor, no a que la Tierra tiemble más. Los picos de 2004–2005 y 2011 "
               "corresponden a las réplicas de los megaterremotos de Sumatra y Japón.")

# ---------------- Validación estadística ----------------
with tab_est:
    st.subheader("¿Los sismos de registro automático son más fuertes que los revisados?")
    st.markdown(
        "En la Tarea 3 se comparó la magnitud promedio de dos grupos de registros: los **revisados por un "
        "sismólogo** y los **automáticos** (casi todos provienen del catálogo histórico ISCGEM, de los primeros "
        "años). Se usó una *prueba t de Welch*, que verifica si la diferencia entre dos promedios es real o "
        "podría deberse al azar."
    )
    g_auto = dff.loc[dff["Status"] == "Automatic", "Magnitude"]
    g_rev = dff.loc[dff["Status"] == "Reviewed", "Magnitude"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Magnitud promedio – automáticos", f"{g_auto.mean():.2f}" if len(g_auto) else "—",
              help=f"{len(g_auto):,} sismos".replace(",", "."))
    c2.metric("Magnitud promedio – revisados", f"{g_rev.mean():.2f}" if len(g_rev) else "—",
              help=f"{len(g_rev):,} sismos".replace(",", "."))

    if len(g_auto) < 2 or len(g_rev) < 2:
        c3.metric("Diferencia", "—")
        st.info("Con los filtros actuales uno de los dos grupos tiene menos de 2 sismos, así que no se puede "
                "hacer la comparación. Amplíe el rango de años (los automáticos se concentran antes de 1990).")
    else:
        t_stat, p_val = stats.ttest_ind(g_auto, g_rev, equal_var=False)
        dif = g_auto.mean() - g_rev.mean()
        c3.metric("Diferencia (automáticos – revisados)", f"{dif:+.2f}")
        if p_val < 0.05:
            mayor = "automáticos" if dif > 0 else "revisados"
            st.success(
                f"**Resultado:** la diferencia es real, no producto del azar: los sismos {mayor} tienen, en "
                f"promedio, una magnitud {abs(dif):.2f} puntos mayor. "
                + ("Es una diferencia **pequeña** en la práctica. " if abs(dif) < 0.3 else "")
                + "La explicación más probable no es el procedimiento de revisión, sino la **época** de los "
                  "registros: los catálogos antiguos solo conservaban los sismos más grandes.")
        else:
            st.info("**Resultado:** con esta selección no hay evidencia suficiente de que los dos grupos tengan "
                    "magnitudes promedio distintas; la diferencia observada podría deberse al azar.")
        with st.expander("Detalle técnico (para especialistas)"):
            st.markdown(
                f"- Prueba t de Welch (varianzas desiguales), nivel de significancia α = 0.05\n"
                f"- H0: la magnitud media es igual en ambos grupos · H1: las medias son diferentes\n"
                f"- Con la selección actual: t = {t_stat:.3f}, valor p = {p_val:.3e}, "
                f"n automáticos = {len(g_auto):,}, n revisados = {len(g_rev):,}\n"
                f"- Resultado original de la Tarea 3 (todo el catálogo): medias 6.006 vs 5.867, "
                f"t = 15.275, valor p = 6.2·10⁻⁵¹ → se rechaza H0".replace(",", "."))

    fig, ax = plt.subplots(figsize=(9, 3.6))
    comp = dff[dff["Status"].isin(["Automatic", "Reviewed"])]
    sns.boxplot(data=comp, x="Magnitude", y="Estado", hue="Estado", palette="Set2", legend=False,
                showfliers=False, ax=ax)
    ax.set(xlabel="Magnitud", ylabel="")
    ax.set_title("Magnitud de los sismos según cómo se registraron", fontweight="bold")
    fig.tight_layout()
    mostrar(fig)

# ---------------- Hallazgos (narrativa para audiencia no técnica) ----------------
with tab_hall:
    st.caption("Esta sección resume el análisis completo y **no cambia con los filtros**.")
    st.header("Lo que nos dicen 52 años de sismos")

    st.subheader("1. ¿Qué analicé?")
    st.markdown(
        "Revisé el registro mundial de **23.412 sismos fuertes** (de magnitud 5.5 o más, capaces de causar "
        "daños) ocurridos entre 1965 y 2016. Para cada uno se conoce la fecha, el lugar, la profundidad a la que "
        "se originó bajo tierra y su fuerza. La información proviene del Servicio Geológico de Estados Unidos.")

    st.subheader("2. ¿Qué encontré?")
    st.markdown(
        "- **Los sismos se concentran en franjas bien definidas** del planeta, sobre todo alrededor del océano "
        "Pacífico, que incluye la costa de Colombia, Ecuador, Perú y Chile.\n"
        "- **8 de cada 10 sismos fuertes se originan cerca de la superficie**, a menos de 70 km de profundidad.\n"
        "- **La profundidad no indica qué tan fuerte será un sismo**: los superficiales y los profundos tienen "
        "fuerzas parecidas. Los más grandes registrados (magnitud 9.1 en Indonesia 2004 y Japón 2011) fueron superficiales.\n"
        "- **Hay en promedio unos 450 sismos fuertes al año.** El número crece levemente, pero solo entre los "
        "más pequeños, porque hoy hay más equipos de medición.\n"
        "- **Los sismos más fuertes suelen ser registrados por más estaciones de medición.** Esto no significa "
        "que tener más estaciones produzca sismos más grandes: un sismo grande se siente más lejos y, por eso, "
        "más estaciones lo captan.")

    g1, g2 = st.columns([3, 2])
    with g1:
        fig, ax = plt.subplots(figsize=(9, 4.6))
        fuertes = df[df["Magnitude"] >= 7]
        ax.scatter(df["Longitude"], df["Latitude"], s=2, color="lightgray", label="Sismo fuerte (5.5 a 6.9)")
        ax.scatter(fuertes["Longitude"], fuertes["Latitude"], s=14, color="#C0392B", label="Sismo muy fuerte (7 o más)")
        ax.set(xlim=(-180, 180), ylim=(-90, 90), xticks=[], yticks=[])
        ax.set_title("¿Dónde tiembla con más fuerza? Las franjas del Pacífico concentran los sismos", fontsize=10,
                     fontweight="bold")
        ax.legend(loc="lower left", fontsize=8)
        fig.tight_layout()
        mostrar(fig)
    with g2:
        fig, ax = plt.subplots(figsize=(6, 4.6))
        pct = df["Clase_Profundidad"].value_counts(normalize=True).reindex(CLASES_PROF) * 100
        etiquetas = ["Cerca de la superficie\n(menos de 70 km)", "Intermedios\n(70 a 300 km)", "Muy profundos\n(más de 300 km)"]
        barras = ax.barh(etiquetas[::-1], pct.values[::-1], color=[COLORES_PROF[c] for c in CLASES_PROF][::-1])
        ax.bar_label(barras, fmt="%.0f%%", padding=3)
        ax.set(xlim=(0, 100), xlabel="Porcentaje de los sismos")
        ax.set_title("La mayoría de los sismos fuertes nace\ncerca de la superficie", fontsize=10, fontweight="bold")
        fig.tight_layout()
        mostrar(fig)

    st.subheader("3. ¿Qué significa?")
    st.markdown(
        "- Los sismos que nacen cerca de la superficie son los que más sacuden el suelo donde vivimos; que sean "
        "la gran mayoría implica que **el riesgo para edificios y personas es alto en las zonas del Pacífico**.\n"
        "- Como la profundidad no anticipa la fuerza, **no se puede descartar un sismo grande** en ninguna zona activa.\n"
        "- El aparente aumento de sismos en el tiempo **no es motivo de alarma**: refleja mejores instrumentos, no "
        "un planeta más activo.\n"
        "- En la región alrededor de Colombia se registraron 271 sismos fuertes en estos 52 años, entre ellos el "
        "de Tumaco de 1979 (magnitud 7.7); 7 de cada 10 fueron cercanos a la superficie.")

    st.subheader("4. ¿Qué se recomendaría?")
    st.markdown(
        "1. **Priorizar la inversión en construcción sismorresistente y en reforzamiento de edificios** en las "
        "ciudades cercanas a la costa pacífica y a las zonas de mayor actividad.\n"
        "2. **Planificar para sismos fuertes en cualquier zona activa**, sin suponer que la profundidad los hará "
        "menos peligrosos.\n"
        "3. **Mantener y ampliar las redes de medición**: más estaciones permiten detectar y medir mejor los "
        "sismos, lo que mejora las alertas y los mapas de amenaza.\n"
        "4. **Al comparar cifras entre décadas, tener en cuenta los cambios en los instrumentos**, para no tomar "
        "decisiones a partir de un aumento que no es real.")

    with st.expander("ℹ️ Acerca del análisis y sus limitaciones"):
        st.markdown(
            "- Solo incluye sismos de magnitud 5.5 o mayor; los pequeños no están en el catálogo.\n"
            "- Mezcla 10 escalas distintas de magnitud y varias agencias de medición.\n"
            "- Incluye 180 explosiones (175 nucleares), que se pueden excluir con el filtro *Tipo de evento*.\n"
            "- Las réplicas de los grandes terremotos aumentan el conteo de ciertos años.\n"
            "- Análisis completo: notebook de la Tarea 3 (EDA) del mismo autor.")

st.divider()
st.caption("Andres Galvan · Programación para el Análisis de Datos (203008069) · Grupo 35 · "
           "Universidad Nacional Abierta y a Distancia – UNAD · Noviembre de 2026")
