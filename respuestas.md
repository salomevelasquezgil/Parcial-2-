
## 1. Registros después de la limpieza
- **Total de registros:** 1125
- **Métodos usados:** `pd.read_csv` + `len`

## 2. Resistencia promedio a 28 días por proveedor (MPa, 2 decimales)
- **Premezclados Norte:** 29.92 MPa
- **Concretera Andina:** 29.31 MPa
- **Mezclas Del Valle:** 27.13 MPa
- **Métodos usados:** filtrado booleano + `groupby` + `mean` + `round`

## 3. Porcentaje de cumplimiento a 28 días por proveedor (1 decimal)
- **Premezclados Norte:** 95.8%
- **Concretera Andina:** 74.5%
- **Mezclas Del Valle:** 59.8%
- **Métodos usados:** comparación vectorizada + `groupby` + `mean` + `round`

## 4. Coeficiente de variación (CV) del índice de resistencia a 28 días por proveedor (1 decimal)
- **Concretera Andina:** 14.5%
- **Mezclas Del Valle:** 10.9%
- **Premezclados Norte:** 6.3%
- **Métodos usados:** `groupby` + `std` + `mean` + `round`

## 5. Porcentaje de cumplimiento por semestre y proveedor con mayor caída
- **Premezclados Norte:** 94.9% (1er semestre, Feb–Jun) | 96.8% (2do semestre, Jul–Nov) | Caída: -1.8 puntos porcentuales (aumentó)
- **Concretera Andina:** 74.2% (1er semestre, Feb–Jun) | 74.8% (2do semestre, Jul–Nov) | Caída: -0.6 puntos porcentuales (aumentó)
- **Mezclas Del Valle:** 79.6% (1er semestre, Feb–Jun) | 39.6% (2do semestre, Jul–Nov) | Caída: 40.0 puntos porcentuales
- **Proveedor con mayor caída entre semestres:** Mezclas Del Valle (40.0 puntos porcentuales)
- **Métodos usados:** `pd.to_datetime` + `dt.month` + `np.where` + `pivot_table` + `idxmax`