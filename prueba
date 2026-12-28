import io
import pandas as pd
import streamlit as st

st.title("Control de Facturación")

archivo_subido = st.file_uploader("Subí tu archivo Excel", type=["xlsx", "xls"])

if archivo_subido is not None:
    df = pd.read_excel(archivo_subido)

    # Selectores para elegir las columnas sin tener que tocar el código
    col_venta = st.selectbox("Columna con el Número de Venta:", df.columns)
    col_factura = st.selectbox("Columna de Factura / Estado:", df.columns)

    resultado = pd.DataFrame({
        "Número de Venta": df[col_venta].astype(str),
        "Estado": df[col_factura].apply(
            lambda x: "Facturado" if pd.notna(x) and str(x).strip() != "" else "Sin facturar"
        )
    })

    # Vista rápida en texto o tabla
    st.dataframe(resultado, use_container_width=True)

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
