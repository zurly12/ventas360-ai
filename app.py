import streamlit as st
import pandas as pd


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
    **Ventas360 AI** es una herramienta de análisis de datos que
    transforma información de ventas en indicadores, visualizaciones
    y recomendaciones para facilitar la toma de decisiones empresariales.

    ### 🚧 Versión inicial

    En esta primera versión puedes cargar un archivo Excel o CSV
    para explorar y validar tus datos de ventas.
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
# PROCESAMIENTO DEL ARCHIVO
# ============================================================

if archivo is not None:

    try:

        # --------------------------------------------------------
        # LECTURA DEL ARCHIVO
        # --------------------------------------------------------

        if archivo.name.lower().endswith(".csv"):
            df = pd.read_csv(archivo)

        elif archivo.name.lower().endswith(".xlsx"):
            df = pd.read_excel(archivo)

        else:
            st.error("Formato de archivo no compatible.")
            st.stop()


        # --------------------------------------------------------
        # MENSAJE DE CONFIRMACIÓN
        # --------------------------------------------------------

        st.success(
            f"Archivo cargado correctamente: {archivo.name}"
        )


        # ========================================================
        # INDICADORES GENERALES
        # ========================================================

        st.subheader("📌 Información general")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Filas",
                f"{df.shape[0]:,}"
            )

        with col2:
            st.metric(
                "Columnas",
                f"{df.shape[1]:,}"
            )

        with col3:
            st.metric(
                "Valores nulos",
                f"{df.isnull().sum().sum():,}"
            )

        with col4:
            st.metric(
                "Duplicados",
                f"{df.duplicated().sum():,}"
            )


        # ========================================================
        # VISTA PREVIA
        # ========================================================

        st.subheader("👀 Vista previa de los datos")

        st.dataframe(
            df.head(20),
            use_container_width=True
        )


        # ========================================================
        # INFORMACIÓN DE COLUMNAS
        # ========================================================

        st.subheader("🔎 Estructura del dataset")

        informacion = pd.DataFrame({
            "Columna": df.columns,
            "Tipo de dato": df.dtypes.astype(str).values,
            "Valores nulos": df.isnull().sum().values,
            "Valores únicos": df.nunique().values
        })

        st.dataframe(
            informacion,
            use_container_width=True,
            hide_index=True
        )


        # ========================================================
        # ESTADÍSTICAS DESCRIPTIVAS
        # ========================================================

        st.subheader("📈 Estadísticas descriptivas")

        estadisticas = df.describe(
            include="all"
        ).transpose()

        st.dataframe(
            estadisticas,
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
        ### Próximamente

        - 📊 KPIs de ventas
        - 📈 Gráficos interactivos
        - 🔍 Análisis de productos
        - 👥 Análisis de clientes
        - 🌎 Análisis geográfico
        - 🤖 Análisis mediante inteligencia artificial
        - 💡 Recomendaciones de negocio
        """
    )


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.divider()

st.caption(
    "Ventas360 AI · Proyecto Final de Análisis de Datos"
)