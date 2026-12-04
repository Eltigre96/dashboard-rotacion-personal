"""
Dashboard: Rotación de personal – IBM HR Analytics Employee Attrition & Performance
Tarea 4 – Programación para el Análisis de Datos (UNAD, 203008069)
Autor: Daniel Marin
"""
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Rotación de personal | IBM HR",
    page_icon="👥",
    layout="wide",
)

RUTA_DATOS = "WA_Fn-UseC_-HR-Employee-Attrition.csv"
COLOR_SE_QUEDO = "#2a78d6"
COLOR_SE_FUE = "#eb6834"
COLORES_ESTADO = {"Se quedó": COLOR_SE_QUEDO, "Se fue": COLOR_SE_FUE}
COLORES_HORAS_EXTRA = {"No": COLOR_SE_QUEDO, "Sí": COLOR_SE_FUE}
ORDEN_EDAD = ["18-29", "30-39", "40-49", "50-60"]
MIN_POR_GRUPO = 10  # mínimo de personas por grupo para comparar con la prueba t

# Nombres en español para las variables que se muestran al usuario
VARIABLES_NUMERICAS = {
    "Salario mensual (USD)": "MonthlyIncome",
    "Edad (años)": "Age",
    "Años en la empresa": "YearsAtCompany",
    "Años de experiencia total": "TotalWorkingYears",
    "Distancia de la casa (km)": "DistanceFromHome",
    "Años desde el último ascenso": "YearsSinceLastPromotion",
}
COLUMNAS_TABLA = {
    "EmployeeNumber": "ID",
    "Age": "Edad",
    "Departamento": "Departamento",
    "JobRole": "Cargo",
    "JobLevel": "Nivel del cargo",
    "MonthlyIncome": "Salario mensual (USD)",
    "Horas extra": "Horas extra",
    "YearsAtCompany": "Años en la empresa",
    "TotalWorkingYears": "Experiencia total (años)",
    "Estado": "Estado",
}


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: str) -> pd.DataFrame:
    """Lee el CSV y agrega columnas en español listas para mostrar."""
    datos = pd.read_csv(ruta)
    datos["Estado"] = datos["Attrition"].map({"Yes": "Se fue", "No": "Se quedó"})
    datos["Horas extra"] = datos["OverTime"].map({"Yes": "Sí", "No": "No"})
    datos["Departamento"] = datos["Department"].map({
        "Research & Development": "Investigación y Desarrollo",
        "Sales": "Ventas",
        "Human Resources": "Recursos Humanos",
    })
    datos["Rango de edad"] = pd.cut(
        datos["Age"], bins=[17, 29, 39, 49, 60], labels=ORDEN_EDAD
    ).astype(str)
    return datos


def fmt(valor: float, decimales: int = 0) -> str:
    """Número con formato colombiano: punto para miles y coma para decimales."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def tasa_rotacion(datos: pd.DataFrame) -> float:
    """Porcentaje de empleados que se fueron."""
    return (datos["Estado"] == "Se fue").mean() * 100 if len(datos) else 0.0


def filtrar(datos, departamentos, horas_extra, edad, salario):
    """Aplica todos los filtros del sidebar con una sola máscara."""
    mascara = (
        datos["Departamento"].isin(departamentos)
        & datos["Age"].between(*edad)
        & datos["MonthlyIncome"].between(*salario)
    )
    if horas_extra != "Todos":
        mascara &= datos["Horas extra"] == horas_extra
    return datos[mascara]


def estilo_grafico(fig, titulo_y=None):
    """Formato común para todos los gráficos."""
    fig.update_layout(
        margin=dict(l=10, r=10, t=60, b=10),
        legend_title_text="",
        font=dict(size=13),
        title_font=dict(size=16),
        plot_bgcolor="white",
        hoverlabel=dict(font_size=13),
        separators=",.",  # coma decimal y punto de miles
    )
    fig.update_yaxes(gridcolor="#e9ecef", title_text=titulo_y)
    # Etiquetas de las barras por fuera y sin recortar
    fig.update_traces(selector=dict(type="bar"), textposition="outside", cliponaxis=False)
    return fig


df = cargar_datos(RUTA_DATOS)
TASA_GENERAL = tasa_rotacion(df)

# ---------------------------------------------------------------------------
# Sidebar: filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filtros")
    st.caption("Todos los números y gráficos se actualizan con estos filtros.")

    opciones_dept = sorted(df["Departamento"].unique())
    filtro_dept = st.multiselect("Departamento", opciones_dept, default=opciones_dept)
    filtro_horas = st.selectbox("¿Hace horas extra?", ["Todos", "Sí", "No"])
    filtro_edad = st.slider("Edad (años)", 18, 60, (18, 60))
    salario_min, salario_max = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    filtro_salario = st.slider(
        "Salario mensual (USD)", salario_min, salario_max, (salario_min, salario_max), step=500
    )

    st.divider()
    st.caption(
        "**Fuente:** IBM HR Analytics Employee Attrition & Performance (Kaggle). "
        "1.470 empleados, datos de práctica creados por IBM."
    )

df_f = filtrar(df, filtro_dept, filtro_horas, filtro_edad, filtro_salario)

# ---------------------------------------------------------------------------
# Encabezado y métricas generales
# ---------------------------------------------------------------------------
st.title("👥 Rotación de personal: ¿quién se va y por qué?")
st.markdown(
    "Análisis de **1.470 empleados** del dataset *IBM HR Analytics – Employee Attrition & "
    "Performance*. Usa los filtros de la izquierda para explorar a un grupo específico."
)

if df_f.empty:
    st.warning("No hay empleados que cumplan esos filtros. Amplía los rangos o elige otro departamento.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Empleados en la selección", fmt(len(df_f)))
diferencia_tasa = tasa_rotacion(df_f) - TASA_GENERAL
k2.metric(
    "Se fueron de la empresa",
    f"{fmt(tasa_rotacion(df_f), 1)} %",
    delta=(f"{'+' if diferencia_tasa > 0 else ''}{fmt(diferencia_tasa, 1)} pts vs. toda la empresa"
           if abs(diferencia_tasa) >= 0.05 else None),
    delta_color="inverse",
    help=f"Porcentaje de empleados que renunciaron. En toda la empresa es {fmt(TASA_GENERAL, 1)} %.",
)
k3.metric("Salario promedio", f"US$ {fmt(df_f['MonthlyIncome'].mean())}")
k4.metric("Edad promedio", f"{fmt(df_f['Age'].mean(), 1)} años")

tab_exp, tab_vis, tab_est, tab_hall, tab_info = st.tabs([
    "📋 Exploración de datos",
    "📊 Visualizaciones",
    "✅ Validación estadística",
    "💡 Hallazgos",
    "ℹ️ Acerca del análisis",
])

# ---------------------------------------------------------------------------
# Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader("Exploración de datos")
    nombre_var = st.selectbox("Variable para calcular las métricas", list(VARIABLES_NUMERICAS))
    columna = VARIABLES_NUMERICAS[nombre_var]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Registros", fmt(df_f[columna].count()))
    m2.metric("Media", fmt(df_f[columna].mean(), 1))
    m3.metric("Desviación estándar", fmt(df_f[columna].std(), 1),
              help="Qué tanto se alejan los valores del promedio. Más alto = grupo más disperso.")
    m4.metric("Mediana", fmt(df_f[columna].median(), 1),
              help="El valor del medio: la mitad está por debajo y la otra mitad por encima.")

    tabla = df_f[list(COLUMNAS_TABLA)].rename(columns=COLUMNAS_TABLA)
    st.dataframe(tabla, hide_index=True, width="stretch", height=380)
    st.download_button(
        "⬇️ Descargar la selección (CSV)",
        tabla.to_csv(index=False).encode("utf-8"),
        file_name="empleados_filtrados.csv",
        mime="text/csv",
    )

# ---------------------------------------------------------------------------
# Visualizaciones (gráficos de la Tarea 3, Parte 3)
# ---------------------------------------------------------------------------
with tab_vis:
    st.subheader("Visualizaciones")
    col_a, col_b = st.columns(2)

    with col_a:
        fig_box = px.box(
            df_f, x="Estado", y="MonthlyIncome", color="Estado",
            color_discrete_map=COLORES_ESTADO, category_orders={"Estado": ["Se quedó", "Se fue"]},
            title="Salario de quienes se quedaron vs. quienes se fueron",
            labels={"Estado": "", "MonthlyIncome": "Salario mensual (USD)"},
        )
        st.plotly_chart(estilo_grafico(fig_box).update_layout(showlegend=False), width="stretch")
        st.caption("Cada caja muestra dónde está la mitad de los salarios; la línea del medio es el salario típico. "
                   "Los puntos sueltos son salarios muy altos (cargos directivos).")

    with col_b:
        tasa_edad = (
            df_f.groupby(["Rango de edad", "Horas extra"])["Estado"]
            .apply(lambda s: (s == "Se fue").mean() * 100)
            .reset_index(name="Porcentaje que se fue")
        )
        tasa_edad["Personas"] = df_f.groupby(["Rango de edad", "Horas extra"]).size().values
        fig_edad = px.bar(
            tasa_edad, x="Rango de edad", y="Porcentaje que se fue", color="Horas extra",
            barmode="group", color_discrete_map=COLORES_HORAS_EXTRA, text_auto=".0f",
            category_orders={"Rango de edad": ORDEN_EDAD, "Horas extra": ["No", "Sí"]},
            hover_data={"Personas": True},
            title="¿Quién se va más? Por edad y horas extra",
        )
        fig_edad.add_hline(y=TASA_GENERAL, line_dash="dash", line_color="gray")
        st.plotly_chart(estilo_grafico(fig_edad, "% de empleados que se fue")
                        .update_layout(legend_title_text="¿Horas extra?"), width="stretch")
        st.caption(f"La línea punteada es el promedio de toda la empresa ({fmt(TASA_GENERAL)} %). "
                   "Las barras naranjas (con horas extra) la superan en todas las edades.")

    col_c, col_d = st.columns(2)

    with col_c:
        fig_violin = px.violin(
            df_f, x="Rango de edad", y="MonthlyIncome", box=True, points=False,
            color="Rango de edad", category_orders={"Rango de edad": ORDEN_EDAD},
            color_discrete_sequence=["#9ecae1", "#6baed6", "#3182bd", "#08519c"],
            title="Cómo se reparten los salarios según la edad",
            labels={"MonthlyIncome": "Salario mensual (USD)"},
        )
        # Sin colas por fuera del rango real de salarios
        fig_violin.update_traces(spanmode="hard", width=0.8)
        st.plotly_chart(estilo_grafico(fig_violin).update_layout(showlegend=False), width="stretch")
        st.caption("Entre más ancha la figura, más personas de ese grupo ganan ese salario. Los jóvenes se concentran abajo.")

    with col_d:
        salario_dept = (
            df_f.groupby(["Departamento", "Estado"])["MonthlyIncome"].mean().reset_index()
        )
        fig_dept = px.bar(
            salario_dept, x="Departamento", y="MonthlyIncome", color="Estado", barmode="group",
            color_discrete_map=COLORES_ESTADO, text_auto=",.0f",
            category_orders={"Estado": ["Se quedó", "Se fue"]},
            title="Salario promedio por departamento",
            labels={"MonthlyIncome": "Salario promedio (USD)", "Departamento": ""},
        )
        st.plotly_chart(estilo_grafico(fig_dept, "Salario promedio (USD)"), width="stretch")
        st.caption("En todos los departamentos, quienes se fueron ganaban menos en promedio.")

# ---------------------------------------------------------------------------
# Validación estadística (prueba t de la Tarea 3, Parte 1)
# ---------------------------------------------------------------------------
with tab_est:
    st.subheader("¿La diferencia de salario es real o puede ser casualidad?")
    st.markdown(
        "Comparamos el salario de quienes **se fueron** con el de quienes **se quedaron**. "
        "La prueba revisa si la diferencia es tan grande que difícilmente sería producto del azar."
    )

    salario_fue = df_f.loc[df_f["Estado"] == "Se fue", "MonthlyIncome"]
    salario_quedo = df_f.loc[df_f["Estado"] == "Se quedó", "MonthlyIncome"]

    if min(len(salario_fue), len(salario_quedo)) < MIN_POR_GRUPO:
        st.info(
            f"Con estos filtros hay muy pocas personas en uno de los grupos "
            f"({len(salario_fue)} se fueron y {len(salario_quedo)} se quedaron). "
            f"Se necesitan al menos {MIN_POR_GRUPO} en cada uno para comparar con confianza. Amplía los filtros."
        )
    else:
        t_stat, p_valor = stats.ttest_ind(salario_fue, salario_quedo, equal_var=False)
        diferencia = salario_quedo.mean() - salario_fue.mean()

        e1, e2, e3 = st.columns(3)
        e1.metric("Salario promedio – se quedaron", f"US$ {fmt(salario_quedo.mean())}")
        e2.metric("Salario promedio – se fueron", f"US$ {fmt(salario_fue.mean())}")
        e3.metric("Diferencia", f"US$ {fmt(abs(diferencia))}")

        if p_valor < 0.05:
            quien = "menos" if diferencia > 0 else "más"
            st.success(
                f"**La diferencia es real.** Quienes se fueron ganaban en promedio "
                f"US$ {fmt(abs(diferencia))} {quien} al mes. Una diferencia así es muy poco probable que "
                "aparezca por simple casualidad."
            )
        else:
            st.warning(
                "**En este grupo no hay una diferencia clara.** Los salarios de quienes se fueron y "
                "quienes se quedaron son parecidos, o hay muy pocos datos para afirmarlo."
            )
        st.markdown(
            "⚠️ **Importante:** esto muestra que el salario y la renuncia **van de la mano**, "
            "no que el salario sea la única causa. Quienes se van también suelen ser más jóvenes "
            "y estar en cargos de entrada."
        )
        with st.expander("Ver detalle técnico (para analistas)"):
            st.markdown(
                f"- Prueba: **t de Student para dos muestras independientes (Welch)**, α = 0,05\n"
                f"- H0: no hay diferencia en el salario promedio entre los dos grupos\n"
                f"- Estadístico t = **{fmt(t_stat, 3)}** · p-value = **{p_valor:.2e}**\n"
                f"- n (se fueron) = {len(salario_fue)} · n (se quedaron) = {len(salario_quedo)}"
            )

# ---------------------------------------------------------------------------
# Hallazgos: narrativa para audiencia no técnica (datos completos)
# ---------------------------------------------------------------------------
with tab_hall:
    st.subheader("Hallazgos para la toma de decisiones")
    st.caption("Esta sección resume la empresa completa (1.470 empleados) y no cambia con los filtros.")

    st.markdown("### ¿Qué analicé?")
    st.markdown(
        "La información de 1.470 empleados de una empresa: su edad, salario, cargo, departamento, "
        "si hacen horas extra y, lo más importante, **si se quedaron o renunciaron**. "
        "En total, **16 de cada 100 empleados se fueron**. Quería entender qué tienen en común "
        "las personas que se van, para saber dónde poner la atención."
    )

    st.markdown("### ¿Qué encontré?")
    h1, h2 = st.columns(2)
    with h1:
        tasa_he = df.groupby("Horas extra")["Estado"].apply(lambda s: (s == "Se fue").mean() * 100)
        tasa_he = tasa_he.reindex(["No", "Sí"]).reset_index(name="De cada 100 se fueron")
        tasa_he["Horas extra"] = tasa_he["Horas extra"].map({"No": "Sin horas extra", "Sí": "Con horas extra"})
        fig_h1 = px.bar(
            tasa_he, x="Horas extra", y="De cada 100 se fueron", color="Horas extra", text_auto=".0f",
            color_discrete_sequence=[COLOR_SE_QUEDO, COLOR_SE_FUE],
            title="Quienes hacen horas extra se van 3 veces más",
        )
        st.plotly_chart(estilo_grafico(fig_h1, "Se fueron (de cada 100)")
                        .update_layout(showlegend=False).update_xaxes(title_text=""), width="stretch")
    with h2:
        salario_tipico = df.groupby("Estado")["MonthlyIncome"].median().reindex(["Se quedó", "Se fue"]).reset_index()
        fig_h2 = px.bar(
            salario_tipico, x="Estado", y="MonthlyIncome", color="Estado", text_auto="$,.0f",
            color_discrete_map=COLORES_ESTADO,
            title="Quienes se van ganan unos US$ 2.000 menos al mes",
        )
        st.plotly_chart(estilo_grafico(fig_h2, "Salario típico al mes (USD)")
                        .update_layout(showlegend=False).update_xaxes(title_text=""), width="stretch")

    st.markdown(
        "1. **Las horas extra son la señal más fuerte.** De quienes hacen horas extra se fue el 31 %; "
        "de quienes no las hacen, solo el 10 %.\n"
        "2. **Los que se van ganan menos.** El salario típico de quienes renunciaron es de unos US$ 3.200 "
        "al mes, frente a US$ 5.200 de quienes se quedaron.\n"
        "3. **Los jóvenes se van más.** Entre los menores de 30 años se fue el 28 %, y entre los "
        "jóvenes que además hacen horas extra, **más de la mitad**.\n"
        "4. **Los cargos directivos casi no se van.** De los empleados con los salarios más altos "
        "(gerentes y directores), solo se fue 1 de cada 20.\n"
        "5. **Experiencia y salario van de la mano.** Los empleados con más años de trabajo suelen "
        "ganar más, sobre todo porque con el tiempo ascienden a cargos de mayor nivel. "
        "Esto no quiere decir que sumar años, por sí solo, suba el sueldo: lo que más pesa es el ascenso."
    )

    st.markdown("### ¿Qué significa?")
    st.markdown(
        "El riesgo de perder gente está en la **base de la empresa**: personas jóvenes, en cargos de "
        "entrada, con salarios bajos y mucha carga de trabajo. Cada renuncia implica buscar, contratar "
        "y entrenar a alguien nuevo, y mientras tanto el equipo trabaja con menos personas. "
        "Estos datos muestran qué rasgos se repiten en quienes se van, aunque no prueban por sí solos "
        "que esas sean las causas."
    )

    st.markdown("### ¿Qué se recomendaría?")
    st.markdown(
        "- **Revisar cómo se reparten las horas extra**, sobre todo en el personal joven, y fijar un límite.\n"
        "- **Revisar los salarios de los cargos de entrada** frente al mercado.\n"
        "- **Mostrar un camino de crecimiento claro** a los nuevos: si saben cómo y cuándo pueden "
        "ascender, tienen más razones para quedarse.\n"
        "- **Hacer seguimiento mensual** a este grupo con un tablero como este y conversar con ellos "
        "antes de que decidan irse."
    )

# ---------------------------------------------------------------------------
# Acerca del análisis
# ---------------------------------------------------------------------------
with tab_info:
    st.subheader("Acerca del análisis")
    st.markdown(
        """
**Datos:** *IBM HR Analytics – Employee Attrition & Performance* (Kaggle). 1.470 empleados y 35 variables,
sin datos faltantes. Son datos **de práctica** creados por científicos de datos de IBM, así que los resultados
ilustran el método y no describen una empresa real.

**Cómo se hizo:** este tablero es la versión para público no técnico del análisis exploratorio (EDA) de la
Tarea 3: métricas descriptivas, comparación entre grupos, detección de valores atípicos y una prueba
t de Student para comparar salarios.

**Limitaciones:**
- Es una foto de un solo momento: no se sabe si las horas extra o el salario bajo ocurrieron antes de la renuncia.
- Se compararon las variables de dos en dos; la edad, el cargo y el salario están muy relacionados entre sí.
- No se conoce el motivo real de cada renuncia.

**Autor:** Daniel Marin · Programación para el Análisis de Datos (203008069) · UNAD · Diciembre de 2026
        """
    )
