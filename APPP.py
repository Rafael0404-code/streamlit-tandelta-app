import streamlit as st
import pandas as pd
import re
import io

st.title("Extractor de valores TanDelta")

st.write("Sube uno o varios archivos `.imf` o `.txt` para extraer los valores de **TanDeltaSTD**, **TanDeltaMean** y **DeltaTanDelta** organizados por fase y paso.")

# Subir archivos
uploaded_files = st.file_uploader("Selecciona los archivos", type=["txt", "imf"], accept_multiple_files=True)

# Patrón robusto para números
pat_num = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"

# Patrón para capturar bloques "Phase ... Sum" con los tres valores
pat_block = re.compile(
    rf"(Phase\s+\d+\s+Step\s+\d+\s+Interval\s+\d+\s+Sum).*?"
    rf"TanDeltaSTD\s*[:=]?\s*({pat_num}).*?"
    rf"TanDeltaMean\s*[:=]?\s*({pat_num}).*?"
    rf"DeltaTanDelta\s*[:=]?\s*({pat_num})",
    re.DOTALL
)

if uploaded_files:
    dfs = []
    for file in uploaded_files:
        texto = file.read().decode("utf-8", errors="ignore")

        resultados = []
        for m in pat_block.finditer(texto):
            fase = m.group(1).strip()
            std = float(m.group(2))
            mean = float(m.group(3))
            delta = float(m.group(4))
            resultados.append([fase, std, mean, delta])

        df_temp = pd.DataFrame(resultados, columns=["Phase/Step", "TanDeltaSTD", "TanDeltaMean", "DeltaTanDelta"])
        df_temp["Source"] = file.name
        dfs.append(df_temp)

    if dfs:
        combined_df = pd.concat(dfs, ignore_index=True)

        st.success("Datos extraídos correctamente ✅")
        st.dataframe(combined_df)

        # Guardar en Excel en memoria
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            for df in dfs:
                nombre = df["Source"].iloc[0].replace(".txt", "").replace(".imf", "")
                df.to_excel(writer, sheet_name=nombre[:31], index=False)
            combined_df.to_excel(writer, sheet_name="Combined", index=False)
        output.seek(0)

        # Botón de descarga
        st.download_button(
            label="📥 Descargar Excel",
            data=output,
            file_name="valores_extraidos_ordenados.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else
