import streamlit as st
import pandas as pd
import plotly.express as px


# ============================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ============================================================

st.set_page_config(
    page_title="Ventas360 AI",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# ENCABEZADO
# ============================================================

st.title("📊 Ventas360 AI")

st.subheader(
    "Análisis inteligente de ventas para apoyar la toma de decisiones"
)

st.markdown(
    """
    **Ventas360 AI** transforma los datos de ventas en información
    útil para identificar productos, vendedores, ciudades y períodos
    con mejor desempeño.
    """
)


# ============================================================
# BARRA LATERAL
# ============================================================

st.sidebar.header("📁 Cargar datos")

archivo = st.sidebar.file_uploader(
    "Selecciona un archivo Excel o CSV",
    type=["xlsx", "csv"]
)


# ============================================================
# FUNCIONES
# ============================================================

def cargar_datos(archivo):
    """
    Lee un archivo CSV o Excel y devuelve un DataFrame.
    """

    if archivo.name.lower().endswith(".csv"):
        return pd.read_csv(archivo)

    if archivo.name.lower().endswith(".xlsx"):
        return pd.read_excel(archivo)

    return None


def preparar_datos(df):
    """
    Limpia y prepara las columnas necesarias para el análisis.
    """

    df = df.copy()

    # Eliminar espacios innecesarios en los nombres de columnas
    df.columns = df.columns.str.strip()

    # Convertir Fecha
    if "Fecha" in df.columns:
        df["Fecha"] = pd.to_datetime(
            df["Fecha"],
            errors="coerce"
        )

    # Convertir Ventas a número
    if "Ventas" in df.columns:
        df["Ventas"] = pd.to_numeric(
            df["Ventas"],
            errors="coerce"
        )

    # Eliminar registros sin fecha o ventas
    if "Fecha" in df.columns and "Ventas" in df.columns:
        df = df.dropna(
            subset=["Fecha", "Ventas"]
        )

    # Crear columna de mes
    if "Fecha" in df.columns:
        df["Mes"] = df["Fecha"].dt.to_period("M").astype(str)

    return df


# ============================================================
# APLICACIÓN PRINCIPAL
# ============================================================

if archivo is not None:

    try:

        # --------------------------------------------------------
        # CARGAR DATOS
        # --------------------------------------------------------

        df = cargar_datos(archivo)

        if df is None:
            st.error("Formato de archivo no compatible.")
            st.stop()

        st.success(
            f"Archivo cargado correctamente: {archivo.name}"
        )


        # --------------------------------------------------------
        # PREPARAR DATOS
        # --------------------------------------------------------

        df = preparar_datos(df)


        # ========================================================
        # VALIDACIÓN DE COLUMNAS
        # ========================================================

        columnas_requeridas = [
            "Fecha",
            "Producto",
            "Vendedor",
            "Ciudad",
            "Ventas"
        ]

        columnas_faltantes = [
            columna
            for columna in columnas_requeridas
            if columna not in df.columns
        ]


        if columnas_faltantes:

            st.error(
                "El archivo no contiene todas las columnas "
                "necesarias para realizar el análisis."
            )

            st.warning(
                "Columnas faltantes: "
                + ", ".join(columnas_faltantes)
            )

            st.info(
                "El dataset debe contener: "
                + ", ".join(columnas_requeridas)
            )

            st.stop()


        # ========================================================
        # INFORMACIÓN GENERAL
        # ========================================================

        st.header("📌 Información general")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Registros",
                f"{len(df):,}"
            )

        with col2:
            st.metric(
                "Ventas totales",
                f"${df['Ventas'].sum():,.0f}"
            )

        with col3:
            st.metric(
                "Productos",
                f"{df['Producto'].nunique():,}"
            )

        with col4:
            st.metric(
                "Vendedores",
                f"{df['Vendedor'].nunique():,}"
            )


        # ========================================================
        # ANÁLISIS PRINCIPAL
        # ========================================================

        st.header("📊 Análisis de ventas")


        # --------------------------------------------------------
        # VENTAS POR PRODUCTO
        # --------------------------------------------------------

        ventas_producto = (
            df.groupby("Producto", as_index=False)["Ventas"]
            .sum()
            .sort_values(
                "Ventas",
                ascending=False
            )
        )

        producto_top = ventas_producto.iloc[0]


        # --------------------------------------------------------
        # VENTAS POR MES
        # --------------------------------------------------------

        ventas_mes = (
            df.groupby("Mes", as_index=False)["Ventas"]
            .sum()
            .sort_values("Mes")
        )

        mes_top = (
            ventas_mes
            .sort_values(
                "Ventas",
                ascending=False
            )
            .iloc[0]
        )


        # --------------------------------------------------------
        # VENTAS POR VENDEDOR
        # --------------------------------------------------------

        ventas_vendedor = (
            df.groupby("Vendedor", as_index=False)["Ventas"]
            .sum()
            .sort_values(
                "Ventas",
                ascending=False
            )
        )

        vendedor_top = ventas_vendedor.iloc[0]


        # --------------------------------------------------------
        # VENTAS POR CIUDAD
        # --------------------------------------------------------

        ventas_ciudad = (
            df.groupby("Ciudad", as_index=False)["Ventas"]
            .sum()
            .sort_values(
                "Ventas",
                ascending=False
            )
        )

        ciudad_top = ventas_ciudad.iloc[0]


        # ========================================================
        # TARJETAS DE RESULTADOS
        # ========================================================

        st.subheader("🏆 Principales resultados")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "📦 Producto con mayores ventas",
                str(producto_top["Producto"]),
                f"${producto_top['Ventas']:,.0f}"
            )

            st.metric(
                "👤 Vendedor con mayores ventas",
                str(vendedor_top["Vendedor"]),
                f"${vendedor_top['Ventas']:,.0f}"
            )

        with col2:

            st.metric(
                "📅 Mes con mayores ventas",
                str(mes_top["Mes"]),
                f"${mes_top['Ventas']:,.0f}"
            )

            st.metric(
                "🌎 Ciudad con mayores ventas",
                str(ciudad_top["Ciudad"]),
                f"${ciudad_top['Ventas']:,.0f}"
            )


        # ========================================================
        # GRÁFICOS
        # ========================================================

        st.subheader("📈 Visualizaciones")


        # --------------------------------------------------------
        # GRÁFICO DE PRODUCTOS
        # --------------------------------------------------------

        fig_producto = px.bar(
            ventas_producto.head(10),
            x="Producto",
            y="Ventas",
            title="Top 10 productos por ventas",
            labels={
                "Producto": "Producto",
                "Ventas": "Ventas ($)"
            }
        )

        fig_producto.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig_producto,
            use_container_width=True
        )


        # --------------------------------------------------------
        # GRÁFICO DE VENTAS MENSUALES
        # --------------------------------------------------------

        fig_mes = px.bar(
            ventas_mes,
            x="Mes",
            y="Ventas",
            title="Ventas por mes",
            labels={
                "Mes": "Mes",
                "Ventas": "Ventas ($)"
            }
        )

        st.plotly_chart(
            fig_mes,
            use_container_width=True
        )


        # --------------------------------------------------------
        # GRÁFICO DE VENDEDORES
        # --------------------------------------------------------

        fig_vendedor = px.bar(
            ventas_vendedor.head(10),
            x="Vendedor",
            y="Ventas",
            title="Top 10 vendedores por ventas",
            labels={
                "Vendedor": "Vendedor",
                "Ventas": "Ventas ($)"
            }
        )

        fig_vendedor.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig_vendedor,
            use_container_width=True
        )


        # --------------------------------------------------------
        # GRÁFICO DE CIUDADES
        # --------------------------------------------------------

        fig_ciudad = px.bar(
            ventas_ciudad,
            x="Ciudad",
            y="Ventas",
            title="Ventas por ciudad",
            labels={
                "Ciudad": "Ciudad",
                "Ventas": "Ventas ($)"
            }
        )

        fig_ciudad.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig_ciudad,
            use_container_width=True
        )


        # ========================================================
        # HALLAZGOS AUTOMÁTICOS
        # ========================================================

        st.header("💡 Hallazgos principales")

        st.markdown(
            f"""
            ### 📦 Producto líder

            El producto **{producto_top['Producto']}** registró
            las mayores ventas acumuladas con un valor de
            **${producto_top['Ventas']:,.0f}**.

            ### 📅 Mejor mes

            El período **{mes_top['Mes']}** presentó el mayor nivel
            de ventas, alcanzando **${mes_top['Ventas']:,.0f}**.

            ### 👤 Mejor vendedor

            El vendedor **{vendedor_top['Vendedor']}** obtuvo las
            mayores ventas acumuladas, con
            **${vendedor_top['Ventas']:,.0f}**.

            ### 🌎 Ciudad líder

            La ciudad **{ciudad_top['Ciudad']}** concentró el mayor
            valor de ventas, con **${ciudad_top['Ventas']:,.0f}**.
            """
        )


        # ========================================================
        # EXPLORACIÓN DE DATOS
        # ========================================================

        with st.expander("🔎 Explorar dataset"):

            st.subheader("Vista previa")

            st.dataframe(
                df.head(20),
                use_container_width=True
            )

            st.subheader("Estructura del dataset")

            informacion = pd.DataFrame({
                "Columna": df.columns,
                "Tipo de dato": [
                    str(tipo)
                    for tipo in df.dtypes
                ],
                "Valores nulos": [
                    df[columna].isnull().sum()
                    for columna in df.columns
                ],
                "Valores únicos": [
                    df[columna].nunique()
                    for columna in df.columns
                ]
            })

            st.dataframe(
                informacion,
                use_container_width=True,
                hide_index=True
            )


        # ========================================================
        # ESTADÍSTICAS
        # ========================================================

        with st.expander("📐 Estadísticas descriptivas"):

            st.dataframe(
                df.describe(
                    include="all"
                ).transpose(),
                use_container_width=True
            )


    # ============================================================
    # MANEJO DE ERRORES
    # ============================================================

    except Exception as error:

        st.error(
            "No fue posible procesar el archivo."
        )

        st.exception(error)


# ============================================================
# ESTADO INICIAL
# ============================================================

else:

    st.info(
        "👈 Carga un archivo Excel o CSV desde el menú lateral "
        "para comenzar el análisis."
    )

    st.markdown(
        """
        ### 📊 Ventas360 AI

        Esta aplicación analizará tus datos de ventas para responder
        preguntas clave del negocio:

        - 📦 ¿Qué producto genera más ventas?
        - 📅 ¿Cuál es el mes con mejores resultados?
        - 👤 ¿Qué vendedor vende más?
        - 🌎 ¿En qué ciudad se concentra la mayor cantidad de ventas?

        ### 🚧 Próximamente

        - Filtros interactivos
        - Análisis de clientes
        - Análisis de rentabilidad
        - Detección de anomalías
        - Inteligencia artificial
        - Recomendaciones de negocio
        """
    )


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.divider()

st.caption(
    "Ventas360 AI · Proyecto Final de Análisis de Datos"
)
