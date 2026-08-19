import streamlit as st
import pandas as pd
import plotly.express as px


# ============================================================
# CONFIGURACIÓN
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
    "Selecciona un archivo CSV o Excel",
    type=["csv", "xlsx"]
)


# ============================================================
# FUNCIONES
# ============================================================

def cargar_datos(archivo):
    """Carga un archivo CSV o Excel."""

    if archivo.name.lower().endswith(".csv"):
        return pd.read_csv(archivo)

    elif archivo.name.lower().endswith(".xlsx"):
        return pd.read_excel(archivo)

    return None


def preparar_datos(df):
    """Prepara los datos para el análisis."""

    df = df.copy()

    # Eliminar espacios en nombres de columnas
    df.columns = df.columns.str.strip()

    # Convertir fecha
    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    # Convertir columnas numéricas
    columnas_numericas = [
        "Units",
        "UnitPrice",
        "DiscountPct",
        "Revenue"
    ]

    for columna in columnas_numericas:

        df[columna] = pd.to_numeric(
            df[columna],
            errors="coerce"
        )

    # Eliminar registros sin fecha o revenue
    df = df.dropna(
        subset=["Date", "Revenue"]
    )

    # Crear mes desde Date como respaldo
    df["Month_Analysis"] = (
        df["Date"]
        .dt.to_period("M")
        .astype(str)
    )

    return df


# ============================================================
# APLICACIÓN PRINCIPAL
# ============================================================

if archivo is not None:

    try:

        # --------------------------------------------------------
        # CARGAR DATASET
        # --------------------------------------------------------

        df = cargar_datos(archivo)

        if df is None:

            st.error(
                "El formato del archivo no es compatible."
            )

            st.stop()


        st.success(
            f"Archivo cargado correctamente: {archivo.name}"
        )


        # --------------------------------------------------------
        # PREPARAR DATOS
        # --------------------------------------------------------

        df = preparar_datos(df)


        # ========================================================
        # VALIDACIÓN
        # ========================================================

        columnas_requeridas = [
            "SaleID",
            "Date",
            "City",
            "Vendor",
            "Product",
            "Units",
            "UnitPrice",
            "DiscountPct",
            "Revenue"
        ]

        columnas_faltantes = [
            columna
            for columna in columnas_requeridas
            if columna not in df.columns
        ]

        if columnas_faltantes:

            st.error(
                "El dataset no contiene todas las columnas "
                "necesarias."
            )

            st.warning(
                "Columnas faltantes: "
                + ", ".join(columnas_faltantes)
            )

            st.write(
                "Columnas encontradas:"
            )

            st.write(
                list(df.columns)
            )

            st.stop()


        # ========================================================
        # INFORMACIÓN GENERAL
        # ========================================================

        st.header("📌 Resumen general")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "💰 Ingresos",
                f"${df['Revenue'].sum():,.0f}"
            )

        with col2:

            st.metric(
                "📦 Unidades vendidas",
                f"{df['Units'].sum():,.0f}"
            )

        with col3:

            st.metric(
                "🧾 Transacciones",
                f"{df['SaleID'].nunique():,}"
            )

        with col4:

            st.metric(
                "🏷️ Productos",
                f"{df['Product'].nunique():,}"
            )


        # ========================================================
        # ANÁLISIS
        # ========================================================

        st.header("🏆 Principales resultados")


        # --------------------------------------------------------
        # PRODUCTO
        # --------------------------------------------------------

        ventas_producto = (
            df.groupby(
                "Product",
                as_index=False
            )
            .agg(
                Revenue=("Revenue", "sum"),
                Units=("Units", "sum")
            )
            .sort_values(
                "Revenue",
                ascending=False
            )
        )

        producto_top = ventas_producto.iloc[0]


        # --------------------------------------------------------
        # MES
        # --------------------------------------------------------

        ventas_mes = (
            df.groupby(
                "Month_Analysis",
                as_index=False
            )["Revenue"]
            .sum()
            .sort_values(
                "Month_Analysis"
            )
        )

        mes_top = (
            ventas_mes
            .sort_values(
                "Revenue",
                ascending=False
            )
            .iloc[0]
        )


        # --------------------------------------------------------
        # VENDEDOR
        # --------------------------------------------------------

        ventas_vendedor = (
            df.groupby(
                "Vendor",
                as_index=False
            )["Revenue"]
            .sum()
            .sort_values(
                "Revenue",
                ascending=False
            )
        )

        vendedor_top = ventas_vendedor.iloc[0]


        # --------------------------------------------------------
        # CIUDAD
        # --------------------------------------------------------

        ventas_ciudad = (
            df.groupby(
                "City",
                as_index=False
            )["Revenue"]
            .sum()
            .sort_values(
                "Revenue",
                ascending=False
            )
        )

        ciudad_top = ventas_ciudad.iloc[0]


        # ========================================================
        # TARJETAS
        # ========================================================

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "📦 Producto líder",
                str(producto_top["Product"]),
                f"${producto_top['Revenue']:,.0f}"
            )

            st.metric(
                "👤 Vendedor líder",
                str(vendedor_top["Vendor"]),
                f"${vendedor_top['Revenue']:,.0f}"
            )

        with col2:

            st.metric(
                "📅 Mejor mes",
                str(mes_top["Month_Analysis"]),
                f"${mes_top['Revenue']:,.0f}"
            )

            st.metric(
                "🌎 Ciudad líder",
                str(ciudad_top["City"]),
                f"${ciudad_top['Revenue']:,.0f}"
            )


        # ========================================================
        # PRODUCTO MÁS VENDIDO POR INGRESOS
        # ========================================================

        st.subheader("📦 Productos con mayores ingresos")

        fig_producto = px.bar(
            ventas_producto.head(10),
            x="Product",
            y="Revenue",
            title="Top 10 productos por ingresos",
            labels={
                "Product": "Producto",
                "Revenue": "Ingresos"
            }
        )

        fig_producto.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig_producto,
            use_container_width=True
        )


        # ========================================================
        # VENTAS POR MES
        # ========================================================

        st.subheader("📅 Evolución mensual")

        fig_mes = px.bar(
            ventas_mes,
            x="Month_Analysis",
            y="Revenue",
            title="Ingresos por mes",
            labels={
                "Month_Analysis": "Mes",
                "Revenue": "Ingresos"
            }
        )

        st.plotly_chart(
            fig_mes,
            use_container_width=True
        )


        # ========================================================
        # VENDEDORES
        # ========================================================

        st.subheader("👤 Rendimiento de vendedores")

        fig_vendedor = px.bar(
            ventas_vendedor.head(10),
            x="Vendor",
            y="Revenue",
            title="Top 10 vendedores por ingresos",
            labels={
                "Vendor": "Vendedor",
                "Revenue": "Ingresos"
            }
        )

        fig_vendedor.update_layout(
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig_vendedor,
            use_container_width=True
        )


        # ========================================================
        # CIUDADES
        # ========================================================

        st.subheader("🌎 Rendimiento por ciudad")

        fig_ciudad = px.bar(
            ventas_ciudad,
            x="City",
            y="Revenue",
            title="Ingresos por ciudad",
            labels={
                "City": "Ciudad",
                "Revenue": "Ingresos"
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
        # HALLAZGOS
        # ========================================================

        st.header("💡 Hallazgos principales")

        st.markdown(
            f"""
            ### 📦 Producto líder

            **{producto_top['Product']}** generó los mayores ingresos,
            con **${producto_top['Revenue']:,.0f}** y
            **{producto_top['Units']:,.0f} unidades vendidas**.

            ### 📅 Mejor mes

            **{mes_top['Month_Analysis']}** fue el período con mayores
            ingresos, alcanzando **${mes_top['Revenue']:,.0f}**.

            ### 👤 Vendedor líder

            **{vendedor_top['Vendor']}** registró los mayores ingresos
            acumulados, con **${vendedor_top['Revenue']:,.0f}**.

            ### 🌎 Ciudad líder

            **{ciudad_top['City']}** concentró los mayores ingresos,
            con **${ciudad_top['Revenue']:,.0f}**.
            """
        )


        # ========================================================
        # EXPLORACIÓN DEL DATASET
        # ========================================================

        with st.expander("🔎 Explorar dataset"):

            st.subheader("Vista previa")

            st.dataframe(
                df.head(20),
                use_container_width=True
            )

            st.subheader("Información de columnas")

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
    # ERRORES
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
        "👈 Carga un archivo CSV o Excel desde el menú lateral "
        "para comenzar el análisis."
    )

    st.markdown(
        """
        ### 📊 Ventas360 AI

        La aplicación analizará:

        - 📦 Productos
        - 📅 Evolución mensual
        - 👤 Vendedores
        - 🌎 Ciudades
        - 📈 Unidades vendidas
        - 💰 Ingresos

        ### 🚧 Próximamente

        - Filtros interactivos
        - Análisis por región
        - Análisis por canal
        - Análisis de descuentos
        - Indicadores de rentabilidad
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