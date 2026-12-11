import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Interventoría Concretos - Valle de Aburrá", layout="wide")

# 1. Leer ensayos_limpio.csv y trabajar solo con ensayos a 28 días
df = pd.read_csv("ensayos_limpio.csv")
df["fecha_vaciado"] = pd.to_datetime(df["fecha_vaciado"])

df_28 = df[df["edad_dias"] == 28].copy()
df_28["cumple"] = df_28["resistencia_mpa"] >= df_28["fc_diseno_mpa"]
df_28["critico"] = df_28["resistencia_mpa"] < (df_28["fc_diseno_mpa"] - 3.5)
df_28["mes_num"] = df_28["fecha_vaciado"].dt.month

mapa_meses = {
    2: "Feb",
    3: "Mar",
    4: "Abr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Ago",
    9: "Sep",
    10: "Oct",
    11: "Nov",
}
df_28["mes_etiqueta"] = df_28["mes_num"].map(mapa_meses)

# 9. Título principal
st.title("Control de Calidad de Concreto — Interventoría Valle de Aburrá")

# 3. Filtros encadenados en el sidebar (Proyecto -> Proveedor -> Rango de meses)
st.sidebar.header("Filtros")

proyectos_disp = sorted(df_28["proyecto"].dropna().unique().tolist())
proyectos_sel = st.sidebar.multiselect(
    "Proyecto",
    options=proyectos_disp,
    default=proyectos_disp,
)

df_f1 = df_28[df_28["proyecto"].isin(proyectos_sel)].copy()

proveedores_disp = sorted(df_f1["proveedor"].dropna().unique().tolist())
proveedores_sel = st.sidebar.multiselect(
    "Proveedor",
    options=proveedores_disp,
    default=proveedores_disp,
)

df_f2 = df_f1[df_f1["proveedor"].isin(proveedores_sel)].copy()

meses_disp = sorted(df_f2["mes_num"].dropna().unique().tolist())

if len(df_f2) == 0 or len(meses_disp) == 0:
    st.warning("Quedaron 0 ensayos con los filtros seleccionados. Con tan pocos datos no se puede comparar.")
    st.stop()

if len(meses_disp) == 1:
    mes_unico = meses_disp[0]
    st.sidebar.caption(f"Mes disponible: {mapa_meses.get(mes_unico, str(mes_unico))}")
    rango_meses = (mes_unico, mes_unico)
else:
    rango_meses = st.sidebar.select_slider(
        "Rango de meses de vaciado",
        options=meses_disp,
        value=(meses_disp[0], meses_disp[-1]),
        format_func={
            2: "Feb",
            3: "Mar",
            4: "Abr",
            5: "May",
            6: "Jun",
            7: "Jul",
            8: "Ago",
            9: "Sep",
            10: "Oct",
            11: "Nov",
        }.get,
    )

df_filtrado = df_f2[
    (df_f2["mes_num"] >= rango_meses[0]) & (df_f2["mes_num"] <= rango_meses[1])
].copy()

# 4. Si quedan menos de 15 ensayos, mostrar st.warning y no mostrar gráficos ni métricas
if len(df_filtrado) < 15:
    st.warning(
        f"Quedaron {len(df_filtrado)} ensayos con los filtros seleccionados. Con tan pocos datos no se puede comparar."
    )
    st.stop()

# 5. Tres métricas con st.metric
st.subheader("Métricas generales (28 días)")
col1, col2, col3 = st.columns(3)
col1.metric("Número de ensayos", f"{len(df_filtrado)}")
col2.metric("Porcentaje de cumplimiento", f"{df_filtrado['cumple'].mean() * 100:.1f}%")
col3.metric("Ensayos críticos", f"{int(df_filtrado['critico'].sum())}")

# 6. Gráfico de líneas: porcentaje de cumplimiento mensual de cada proveedor
st.subheader("Porcentaje de cumplimiento mensual por proveedor")
df_mensual = df_filtrado.sort_values("mes_num").copy()
df_mensual["periodo"] = (
    df_mensual["mes_num"].astype(str).str.zfill(2) + " - " + df_mensual["mes_etiqueta"]
)
pivot_mensual = (
    df_mensual.pivot_table(
        index="periodo",
        columns="proveedor",
        values="cumple",
        aggfunc="mean",
    )
    * 100
).round(1)
st.line_chart(pivot_mensual)

# 7. Gráfico de barras comparando proveedores en un indicador elegido (Resistencia promedio en MPa)
st.subheader("Resistencia promedio a 28 días por proveedor (MPa)")
barras_res = df_filtrado.groupby("proveedor")["resistencia_mpa"].mean().round(2)
st.bar_chart(barras_res)

# 8. Tabla resumen por proveedor (número de ensayos, cumplimiento %, índice promedio y CV)
st.subheader("Resumen por proveedor")
grp_prov = df_filtrado.groupby("proveedor")
resumen = pd.DataFrame(
    {
        "n_ensayos": grp_prov["resistencia_mpa"].count(),
        "porcentaje_cumplimiento": (grp_prov["cumple"].mean() * 100).round(1),
        "indice_resistencia_promedio": grp_prov["indice_resistencia"].mean().round(3),
        "cv": ((grp_prov["indice_resistencia"].std() / grp_prov["indice_resistencia"].mean()) * 100).round(1),
    }
)
st.dataframe(resumen, use_container_width=True)