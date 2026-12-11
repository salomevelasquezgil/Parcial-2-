import numpy as np
import pandas as pd

# Leer el archivo limpio
df = pd.read_csv("ensayos_limpio.csv")
df["fecha_vaciado"] = pd.to_datetime(df["fecha_vaciado"])

# 1. ¿Cuantos registros quedaron despues de la limpieza?
total_registros = len(df)
print("1. Registros despues de la limpieza:", total_registros)

# Filtrar ensayos a 28 dias y calcular si cumplen (resistencia_mpa >= fc_diseno_mpa)
df_28 = df[df["edad_dias"] == 28].copy()
df_28["cumple"] = df_28["resistencia_mpa"] >= df_28["fc_diseno_mpa"]

# 2. Resistencia promedio a 28 dias por proveedor (MPa, 2 decimales)
res_prom_28 = df_28.groupby("proveedor")["resistencia_mpa"].mean().round(2)
print("\n2. Resistencia promedio a 28 dias por proveedor (MPa):")
print(res_prom_28)

# 3. Porcentaje de cumplimiento a 28 dias por proveedor (1 decimal)
pct_cumple_28 = (df_28.groupby("proveedor")["cumple"].mean() * 100).round(1)
print("\n3. Porcentaje de cumplimiento a 28 dias por proveedor (%):")
print(pct_cumple_28)

# 4. CV del indice de resistencia a 28 dias por proveedor (1 decimal)
grp_indice = df_28.groupby("proveedor")["indice_resistencia"]
cv_28 = ((grp_indice.std() / grp_indice.mean()) * 100).round(1)
print("\n4. CV del indice de resistencia a 28 dias por proveedor (%):")
print(cv_28)

# 5. Porcentaje de cumplimiento por semestre (S1: feb-jun, S2: jul-nov) y mayor caida
mes = df_28["fecha_vaciado"].dt.month
df_28["semestre"] = np.where(
    mes.between(2, 6),
    "Primer semestre (Feb-Jun)",
    np.where(mes.between(7, 11), "Segundo semestre (Jul-Nov)", "Otro"),
)

df_sem = df_28[
    df_28["semestre"].isin(["Primer semestre (Feb-Jun)", "Segundo semestre (Jul-Nov)"])
].copy()

tabla_sem = (
    df_sem.pivot_table(
        index="proveedor",
        columns="semestre",
        values="cumple",
        aggfunc="mean",
    )
    * 100
)
tabla_sem["caida_s1_a_s2"] = (
    tabla_sem["Primer semestre (Feb-Jun)"] - tabla_sem["Segundo semestre (Jul-Nov)"]
)

print("\n5. Cumplimiento por semestre (%) y caida S1 -> S2:")
print(tabla_sem.round(1))
print("Mayor caida entre semestres:", tabla_sem["caida_s1_a_s2"].idxmax())