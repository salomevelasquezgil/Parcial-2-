import numpy as np
import pandas as pd

# 1. Leer archivo original como texto sin modificarlo
df = pd.read_csv("dataset.csv", dtype=str)

# 2. Renombrar columnas en el orden exacto solicitado
df.columns = [
    "id_ensayo",
    "proyecto",
    "elemento",
    "proveedor",
    "fc_diseno_mpa",
    "fecha_vaciado",
    "edad_dias",
    "diametro_mm",
    "carga_kn",
    "asentamiento_cm",
    "temperatura_c",
    "laboratorista",
]

# 3. Convertir marcadores de dato ausente a NaN en cada columna
marcadores_ausentes = ["-", "sin dato", "na", "n/a", "null", "none", "nan", ""]
df["id_ensayo"] = df["id_ensayo"].where(
    ~df["id_ensayo"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["proyecto"] = df["proyecto"].where(
    ~df["proyecto"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["elemento"] = df["elemento"].where(
    ~df["elemento"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["proveedor"] = df["proveedor"].where(
    ~df["proveedor"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["fc_diseno_mpa"] = df["fc_diseno_mpa"].where(
    ~df["fc_diseno_mpa"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["fecha_vaciado"] = df["fecha_vaciado"].where(
    ~df["fecha_vaciado"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["edad_dias"] = df["edad_dias"].where(
    ~df["edad_dias"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["diametro_mm"] = df["diametro_mm"].where(
    ~df["diametro_mm"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["carga_kn"] = df["carga_kn"].where(
    ~df["carga_kn"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["asentamiento_cm"] = df["asentamiento_cm"].where(
    ~df["asentamiento_cm"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["temperatura_c"] = df["temperatura_c"].where(
    ~df["temperatura_c"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)
df["laboratorista"] = df["laboratorista"].where(
    ~df["laboratorista"].str.strip().str.lower().isin(marcadores_ausentes), np.nan
)

# 4. Limpiar textos (sin espacios sobrantes y formato título)
df["proyecto"] = df["proyecto"].str.strip().str.title()
df["elemento"] = df["elemento"].str.strip().str.title()
df["proveedor"] = df["proveedor"].str.strip().str.title()
df["laboratorista"] = df["laboratorista"].str.strip().str.title()

# 5. Eliminar id_ensayo repetidos conservando la primera aparición
df = df.drop_duplicates(subset=["id_ensayo"], keep="first").copy()

# 6. Convertir fc_diseno_mpa a numerico en MPa
mapa_fc = {
    "21": 21.0,
    "21 mpa": 21.0,
    "3000 psi": 21.0,
    "28": 28.0,
    "28 mpa": 28.0,
    "4000 psi": 28.0,
    "35": 35.0,
    "35 mpa": 35.0,
    "5000 psi": 35.0,
}
df["fc_diseno_mpa"] = df["fc_diseno_mpa"].str.strip().str.lower().map(mapa_fc)

# 7. Convertir fecha_vaciado a fecha (soporta dd/mm/yyyy y yyyy-mm-dd)
texto_fecha = df["fecha_vaciado"].str.strip()
fechas_slash = pd.to_datetime(
    texto_fecha.where(texto_fecha.str.contains("/", na=False)),
    format="%d/%m/%Y",
    errors="coerce",
)
fechas_guion = pd.to_datetime(
    texto_fecha.where(texto_fecha.str.contains("-", na=False)),
    format="%Y-%m-%d",
    errors="coerce",
)
df["fecha_vaciado"] = fechas_slash.combine_first(fechas_guion)

# 8. Convertir columnas numéricas y cambiar coma decimal por punto
df["edad_dias"] = pd.to_numeric(df["edad_dias"].str.strip(), errors="coerce")
df["diametro_mm"] = pd.to_numeric(df["diametro_mm"].str.strip(), errors="coerce")
df["carga_kn"] = pd.to_numeric(
    df["carga_kn"].str.strip().str.replace(",", ".", regex=False), errors="coerce"
)
df["asentamiento_cm"] = pd.to_numeric(
    df["asentamiento_cm"].str.strip().str.replace(",", ".", regex=False), errors="coerce"
)
df["temperatura_c"] = pd.to_numeric(
    df["temperatura_c"].str.strip().str.replace(",", ".", regex=False), errors="coerce"
)

# 9. Corregir diametro a 100 mm o 150 mm sin eliminar registros
df["diametro_mm"] = df["diametro_mm"].replace({10: 100, 15: 150})

# 10. Filtrar edades validas (7, 14, 28) y carga valida (> 0 y no nula)
df = df[df["edad_dias"].isin([7, 14, 28])].copy()
df = df[df["carga_kn"].notna() & (df["carga_kn"] > 0)].copy()

# 11. Calcular resistencia_mpa y eliminar registros con resistencia > 80 MPa
area_mm2 = np.pi * ((df["diametro_mm"] / 2.0) ** 2)
df["resistencia_mpa"] = (df["carga_kn"] * 1000.0) / area_mm2
df = df[df["resistencia_mpa"].notna() & (df["resistencia_mpa"] <= 80.0)].copy()

# 12. Rangos validos para temperatura [5, 40] y asentamiento [0, 25] -> fuera de rango a NaN (sin imputar)
df["temperatura_c"] = df["temperatura_c"].where(
    (df["temperatura_c"] >= 5.0) & (df["temperatura_c"] <= 40.0), np.nan
)
df["asentamiento_cm"] = df["asentamiento_cm"].where(
    (df["asentamiento_cm"] >= 0.0) & (df["asentamiento_cm"] <= 25.0), np.nan
)

# 13. Calcular indice_resistencia y guardar ensayos_limpio.csv
df["indice_resistencia"] = df["resistencia_mpa"] / df["fc_diseno_mpa"]
df.to_csv("ensayos_limpio.csv", index=False)
print("Listo! Registros en ensayos_limpio.csv:", len(df))