# Resolución de empresas

> Código: [`etl/empresas.py`](../etl/empresas.py) · salida: [`data/public/empresas.csv`](../data/public/empresas.csv) ·
> decisión [D-006](DECISIONES.md). Corte: anuarios SUNAT 2010–2025.

## El problema

SUNAT publica la **razón social**, no el RUC. La misma empresa aparece escrita de varias formas («CAMPOSOL S.A.» /
«CAMPOSOL S A»; «OLAM AGRO PER┌» por una tilde mal codificada) y, cuando cambia de nombre, parece otra empresa.
Sin unificar, el ranking de 2024 muestra a Virú con US$ 0.

## Las reglas (objetivas, sin juicio humano)

| Regla | Qué hace | Ejemplo |
|---|---|---|
| **R1 · Mismo nombre normalizado** | Mayúsculas, sin tildes ni puntuación, sin forma societaria (S.A.C., S.R.L., «SOCIEDAD ANONIMA CERRADA», «EN LIQUIDACION», BIC…), CIA = COMPAÑIA, caracteres mal codificados corregidos | «CIA.INTERNACIONAL DEL CAFE S.A.C.» = «COMPAÑIA INTERNACIONAL DEL CAFE SOCIEDAD ANONIMA CERRADA» |
| **R2 · Puente entre ediciones** | Cada edición repite el año anterior. Si un nombre desaparece y otro aparece con **exactamente el mismo valor al centavo** en ese año, es la misma empresa (SUNAT renombró el RUC). Solo si hay reemplazo real: el viejo ya no está en la edición siguiente y el nuevo no estaba en la anterior | «SOCIEDAD AGRICOLA VIRU S.A.» 2016 = US$ 154,35 M (ed. 2016) = «VIRU S.A.» 2016 (ed. 2017) |

**No se unen** nombres solo parecidos (p. ej. «CARTAVIO» y «CARTAVIO RUM COMPANY», que coexisten en 2025): pueden ser
empresas distintas.

**Personas naturales:** SUNAT ya reemplaza su nombre por «Ley 29733 Protección de datos personales». Son personas
distintas: van al código `PN`, nunca se unen entre sí ni aparecen en los rankings (D-005).

## Resultado

- 2 643 nombres publicados → **2 477 empresas** (155 con más de un nombre; 256 puentes entre ediciones).
- Consistencia (regla Q04 en [CALIDAD.md](CALIDAD.md)): 6 042 pares empresa-año en dos ediciones, 9 distintos (99,85 %).

### Empresas del ranking agro con más de un nombre

| Empresa (nombre más reciente) | También publicada como | Regla |
|---|---|---|
| VIRU S.A. | SOCIEDAD AGRICOLA VIRU S.A. · VIRÚ GROUP PERÚ S.A. | R2 |
| OLAM AGRO PERÚ S.A.C. | OLAM AGRO PER┌ S.A.C. · OUTSPAN PERU S.A.C. | R1+R2 |
| AGRICOLA CERRO PRIETO S.A. | AGRICOLA CERRO PRIETO S.A.C. | R1+R2 |
| LECHE GLORIA S.A. | GLORIA S A | R2 |
| ED&F MAN VOLCAFE PERU S.A. | PROCESADORA DEL SUR S.A. | R2 |
| LOUIS DREYFUS COMPANY PERU S.R.L. | LOUIS DREYFUS COMMODITIES PERU SRL | R2 |
| COMPAÑIA INTERNACIONAL DEL CAFE S.A.C. | CIA.INTERNACIONAL DEL CAFE S.A.C. | R1+R2 |
| COOPERATIVA AGRARIA CAFETALERA CENFROCAFE PERU | COOPERATIVA DE SERVICIOS MULTIPLES CENFROCAFE PERU | R2 |
| CENTRAL DE COOPERATIVAS AGRARIAS CAFETALERAS COCLA LTDA. N° 281 | (misma, con un espacio de más) | R2 |
| CONSORCIO DE PRODUCTORES DE FRUTA S.A. · PRONATUR S.A.C. · CAFÉ MONTEVERDE S.A.C. | variantes de forma societaria | R1 |

## Casos a vigilar

- **Grupos con dos razones sociales a la vez:** en 2025 coexisten «VIRU S.A.» (nueva) y «VIRÚ GROUP PERÚ S.A.»; las
  reglas las suman como grupo Virú. Lo mismo con Ferreycorp y Ferreyros.
- **Razones sociales idénticas con RUC distintos** (p. ej. dos «AGRICOLA SAN JOSE S.A.» en 2015): sin RUC no se
  pueden separar; se suman.
- **Posible puente falso:** cooperativas cafeteras ACPC Pichanaki y Oro Verde (2014). Pendiente de revisión.
