import io
import pandas as pd
import streamlit as st

st.title("Control de Facturación")

archivo_subido = st.file_uploader("Subí tu archivo Excel", type=["xlsx", "xls"])

if archivo_subido is not None:
    df = pd.read_excel(archivo_subido)

    # Limpiamos espacios extra en los nombres de las columnas por las dudas
    df.columns = df.columns.astype(str).str.strip()

    col_venta = "# de venta"
    col_factura = "Factura adjunta"

    if col_venta not in df.columns or col_factura not in df.columns:
        st.error(
            f"No se encontraron las columnas '{col_venta}' y/o '{col_factura}'. "
            f"Columnas detectadas: {list(df.columns)}"
        )
    else:
        resultado = pd.DataFrame({
            "# de venta": df[col_venta].astype(str),
            "Estado": df[col_factura].apply(
                lambda x: "Facturado" if pd.notna(x) and str(x).strip() != "" else "Sin facturar"
            )
        })

        # Métricas rápidas arriba
        col1, col2, col3 = st.columns(3)
        col1.metric("Total de ventas", len(resultado))
        col2.metric("Facturadas", (resultado["Estado"] == "Facturado").sum())
        col3.metric("Sin facturar", (resultado["Estado"] == "Sin facturar").sum())

        # Tabla limpia
        st.dataframe(resultado, use_container_width=True)

        # Vista en texto con formato "# de venta -- Estado"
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
