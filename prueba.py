import io
import pandas as pd
import streamlit as st

st.title("Control de Facturación")

archivo_subido = st.file_uploader("Subí tu archivo Excel", type=["xlsx", "xls"])

if archivo_subido is not None:
    col_venta = "# de venta"
    col_factura = "Factura adjunta"

    # 1. Detecta automáticamente en qué fila están los encabezados
    preview = pd.read_excel(archivo_subido, header=None, nrows=20)
    fila_encabezado = None

    for idx, row in preview.iterrows():
        valores = [str(v).strip() for v in row.values if pd.notna(v)]
        if col_venta in valores and col_factura in valores:
            fila_encabezado = idx
            break

    if fila_encabezado is None:
        st.error(
            f"No se encontraron las columnas '{col_venta}' y '{col_factura}' en las primeras 20 filas."
        )
    else:
        # 2. Lee el archivo usando la fila exacta como encabezado
        archivo_subido.seek(0)
        df = pd.read_excel(archivo_subido, header=fila_encabezado)
        df.columns = df.columns.astype(str).str.strip()

        # Eliminamos filas vacías sin número de venta
        df = df[df[col_venta].notna()].copy()

        def clasificar_estado(valor):
            if pd.isna(valor):
                return "Sin facturar"
            texto = str(valor).strip().lower()
            if texto == "" or texto == "factura no adjunta":
                return "Sin facturar"
            return "Facturado"

        resultado = pd.DataFrame({
            "# de venta": df[col_venta].astype(str),
            "Estado": df[col_factura].apply(clasificar_estado)
        })

        # Métricas rápidas
        col1, col2, col3 = st.columns(3)
        col1.metric("Total de ventas", len(resultado))
        col2.metric("Facturadas", (resultado["Estado"] == "Facturado").sum())
        col3.metric("Sin facturar", (resultado["Estado"] == "Sin facturar").sum())

        # Tabla limpia
        st.dataframe(resultado, use_container_width=True)

        # Vista en texto: "# de venta -- Estado"
        with st.expander("Ver como lista de texto"):
            texto = "\n".join(
                f"{row['# de venta']} -- {row['Estado']}"
                for _, row in resultado.iterrows()
            )
            st.text_area("Resultado", texto, height=250)

        # Botón para descargar el Excel limpio
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            resultado.to_excel(writer, index=False, sheet_name="Facturacion")

        st.download_button(
            label="Descargar resultado en Excel",
            data=buffer.getvalue(),
            file_name="estado_facturacion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
