"""Ficha de cada medida del tablero: qué tipo de indicador es, qué pregunta responde y POR QUÉ se calcula así.

Es la única fuente de esa explicación. De aquí salen:
- la descripción que Power BI muestra al pasar el mouse sobre la medida (`generar_medidas.py` → TMDL `///`);
- `docs/INDICADORES.md` (documentación) y `data/public/indicadores.json` (tablero web), con `generar_docs.py`.

Tipos de indicador (David Parmenter, *Key Performance Indicators*, 4.ª ed., Wiley 2019), los mismos de los artículos
«Cómo armar un buen KPI» e «Idioma de una agroexportadora» de rcruzh.com:
- KRI · indicador clave de resultado: el resultado acumulado de muchas acciones; dice si la estrategia funcionó.
- RI  · indicador de resultado: lo que lograron varios equipos juntos, sin mostrar qué aportó cada uno.
- PI  · indicador de desempeño: lo que un equipo concreto debe ejecutar.
- KPI · un PI que mide un factor crítico de éxito y lo sigue la alta dirección.
Además: «Cálculo» (medida auxiliar que otras usan) y «Formato» (texto, color o imagen para mostrar).

Este tablero mira el MERCADO (todo el sector), no una empresa: ningún equipo ejecuta directamente sus cifras. Por eso
aquí hay KRI y RI, y ningún PI ni KPI. Una agroexportadora los usa como referencia para fijar y leer sus propios KPI.

Forma (cómo se construye el número): Suma, Razón (A ÷ B de distinta naturaleza), Proporción (parte ÷ todo),
Variación (cambio relativo), Posición, Conteo, Texto.
"""
from __future__ import annotations

TIPOS = {
    "KRI": "Indicador clave de resultado: dice si al sector, en conjunto, le fue bien.",
    "RI": "Indicador de resultado: lo que logró un cultivo, un destino o un grupo de empresas.",
    "Cálculo": "Medida auxiliar: no se lee sola; otras medidas la usan.",
    "Formato": "Texto, color o imagen para mostrar otra medida.",
}

# nombre → ficha. Claves: tipo, forma, pregunta, como (fórmula en palabras), porque; opcionales: trampa, contrapeso.
FICHAS: dict[str, dict[str, str]] = {
    # --- 1 Valor ---
    "Exportación US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "¿Cuánto vendió el Perú al exterior, en dólares, en el periodo y los cultivos elegidos?",
        "como": "Suma del valor FOB de las subpartidas agro del cuadro mensual G7 de SUNAT.",
        "porque": ("FOB (*free on board*) es el valor de la mercadería puesta en el puerto peruano, sin flete ni seguro "
                   "internacional: es lo que recibe el exportador y la base que usa SUNAT, así que se puede comparar entre "
                   "años y con cualquier publicación oficial. Se usa el G7 (mensual) y no el anuario porque trae el año "
                   "en curso mes a mes, que es como se viven las campañas (D-009)."),
        "trampa": "Sin filtro es el total agro (KRI); con un cultivo elegido pasa a ser el resultado de ese cultivo (RI).",
        "contrapeso": "Peso toneladas y Precio US$/kg: más dólares pueden venir de mejor precio y no de más fruta.",
    },
    "Exportación millones US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "Lo mismo que Exportación US$, en millones para leerlo de un vistazo.",
        "como": "Exportación US$ ÷ 1 000 000.",
        "porque": "Las cifras del sector están en miles de millones; en millones con un decimal se leen y comparan mejor.",
    },
    "Exportación mensual millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cómo se reparte la venta a lo largo del año? Es la curva de la campaña.",
        "como": "La misma Exportación millones US$, puesta en un eje de meses.",
        "porque": ("Cada cultivo tiene su ventana. En 2025 (G7): la uva vendió el 76 % entre noviembre y enero; el arándano, "
                   "el 74 % entre agosto y noviembre; la palta, de marzo a setiembre; el mango, de diciembre a marzo. Un "
                   "total anual esconde cuándo se juega la campaña."),
    },
    "Último mes del año": {
        "tipo": "Cálculo", "forma": "Posición",
        "pregunta": "¿Hasta qué mes hay datos del año elegido?",
        "como": "El mayor mes con datos en el G7 para ese año, sin importar los demás filtros.",
        "porque": ("Es la base de la comparación justa: si el año en curso llega a setiembre, el año anterior también se "
                   "corta en setiembre. Usa ALL para que un cultivo sin ventas en el último mes no corte el periodo."),
    },
    "Periodo": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "¿Qué periodo se está comparando? (p. ej. «Ene–set 2026»).",
        "como": "Si el año está completo, «Año 2025»; si no, «Ene–<último mes> <año>».",
        "porque": "Una cifra sin su periodo se malinterpreta: deja escrito que el año en curso no está completo.",
    },
    "Exportación año anterior": {
        "tipo": "Cálculo", "forma": "Suma",
        "pregunta": "¿Cuánto se vendió en el mismo periodo del año anterior?",
        "como": "Exportación US$ del año − 1, solo de enero hasta el Último mes del año elegido.",
        "porque": ("Enero–setiembre fue solo el 65,6 % del agro de 2025: comparar ene–set 2026 contra todo 2025 daría una "
                   "caída falsa de un tercio. Se recorta al mismo periodo para comparar iguales con iguales."),
        "trampa": "Sin el recorte, cada año en curso parece una crisis hasta diciembre.",
    },
    "Variación %": {
        "tipo": "KRI", "forma": "Variación",
        "pregunta": "¿Cuánto creció o cayó la exportación frente al mismo periodo del año anterior?",
        "como": "(Exportación US$ − Exportación año anterior) ÷ Exportación año anterior.",
        "porque": ("La variación interanual del mismo periodo elimina la estacionalidad: enero siempre vende distinto que "
                   "diciembre, pero enero 2026 contra enero 2025 sí es comparable. DIVIDE devuelve vacío si no hay base, "
                   "en vez de un error."),
        "trampa": "Es en dólares corrientes: una subida puede ser precio y no volumen (mira Precio US$/kg).",
    },
    "Participación %": {
        "tipo": "RI", "forma": "Proporción",
        "pregunta": "¿Qué parte de toda la agroexportación es este cultivo o producto?",
        "como": "Exportación US$ del cultivo ÷ Exportación US$ de todos los cultivos (ALL quita el filtro de cultivo).",
        "porque": ("Muestra la dependencia del sector: si cuatro frutas son más de la mitad del agro, un mal año de una "
                   "se siente en todo el país."),
    },
    "Agro total BCRP millones US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "¿Cuánto suma la agroexportación no tradicional según el Banco Central?",
        "como": "Suma de la serie mensual PN38830BM del BCRP (ya viene en millones).",
        "porque": ("Es la cifra oficial de referencia y llega un mes antes que algunos cuadros de SUNAT. Sirve de contraste: "
                   "si la suma por subpartidas se aleja mucho del BCRP, algo falla en la clasificación."),
    },
    "Último mes SUNAT": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "¿Cuál es el último mes publicado por SUNAT?",
        "como": "El mes más reciente del G7, sin filtros, como texto («setiembre 2026»).",
        "porque": "Fecha de corte visible: quien lee sabe de cuándo es el dato antes de sacar conclusiones.",
    },
    # --- 2 Peso y precio ---
    "Peso toneladas": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuántas toneladas se exportaron?",
        "como": "Suma del peso neto (kg) del cuadro anual G9 ÷ 1 000.",
        "porque": ("Separa el volumen del precio. Solo existe para años cerrados porque SUNAT publica el peso en el cuadro "
                   "anual G9; para el año en curso la tarjeta dice «al cierre del año» en lugar de inventar un número."),
    },
    "Precio US$/kg": {
        "tipo": "RI", "forma": "Razón",
        "pregunta": "¿A cuánto se vendió en promedio cada kilo?",
        "como": "Σ valor FOB ÷ Σ peso neto, ambos del G9 (suma de dólares sobre suma de kilos).",
        "porque": ("Es un precio promedio ponderado: un producto que vende mucho pesa más. Se calcula como cociente de "
                   "sumas y nunca como promedio de precios, por la misma razón que el caso de las jabas del artículo agro."),
        "trampa": ("Promediar los precios de cada subpartida le daría el mismo peso a una que vende 5 t que a otra que vende "
                   "50 000 t. Además, si cambia la mezcla (más congelado, menos fresco) el precio promedio cambia aunque "
                   "ningún precio se mueva."),
    },
    "Volumen texto": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Peso toneladas para la tarjeta («<n> mil t» o «al cierre del año»).",
        "como": "Peso toneladas ÷ 1 000 con el sufijo «mil t»; si no hay dato, el aviso.",
        "porque": "Una tarjeta vacía parece un error; el aviso explica por qué no hay número.",
    },
    "Precio texto": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Precio US$/kg para la tarjeta, o «al cierre del año».",
        "como": "Precio con dos decimales y «US$/kg»; si no hay dato, el aviso.",
        "porque": "Igual que Volumen texto.",
    },
    # --- 3 Formato ---
    "Color variación": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Verde si la variación es positiva o cero; rojo si es negativa.",
        "como": "Condición sobre Variación %.",
        "porque": "El color se acompaña siempre de ▲/▼ y del número, para quien no distingue rojo y verde.",
    },
    "Variación texto": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "La variación con flecha («▲ 15,4 %»).",
        "como": "Flecha según el signo + valor absoluto con un decimal.",
        "porque": "La flecha comunica la dirección sin depender del color.",
    },
    "SVG Cultivo": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Ficha visual de cada cultivo: ícono, valor, variación, precio y participación.",
        "como": "Arma una imagen SVG con las medidas del cultivo y la entrega como dirección de imagen (ImageUrl).",
        "porque": ("Power BI gratuito no admite visuales de AppSource; una imagen SVG generada por DAX permite una ficha "
                   "propia con los íconos del sitio. Los % y # se escapan (%25, %23) para que la dirección sea válida."),
    },
    # --- 4 Empresas ---
    "Exportación empresa US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto exportó cada empresa en el sector agropecuario no tradicional?",
        "como": "Suma del valor FOB del cuadro «principales empresas por sector» del anuario SUNAT.",
        "porque": ("SUNAT publica las 10 primeras y el RESTO, y la suma cuadra al dólar con su total (control Q01). Es la "
                   "única cifra oficial por empresa; no dice qué cultivo vende cada una."),
    },
    "Exportación empresa millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "Exportación empresa US$ en millones.",
        "como": "Exportación empresa US$ ÷ 1 000 000.",
        "porque": "Misma escala que el resto del tablero.",
    },
    "Top 10 millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "La venta de cada una de las 10 primeras, sin la fila RESTO.",
        "como": "Exportación empresa millones US$, en blanco cuando la fila es RESTO.",
        "porque": "RESTO suma cientos de empresas; en un gráfico de barras aplastaría a las diez que se quieren comparar.",
    },
    "Puesto": {
        "tipo": "RI", "forma": "Posición",
        "pregunta": "¿En qué lugar del ranking agro quedó la empresa ese año?",
        "como": "El rango que publica SUNAT (MIN para que una empresa unificada muestre su mejor puesto).",
        "porque": "Se usa el puesto de la fuente, no uno recalculado, para que coincida con lo que cualquiera ve en SUNAT.",
    },
    "Participación empresa %": {
        "tipo": "RI", "forma": "Proporción",
        "pregunta": "¿Qué parte de toda la agroexportación hizo esta empresa?",
        "como": "Exportación de la empresa ÷ exportación de todas las empresas (incluido RESTO).",
        "porque": "El total incluye RESTO, así que el denominador es el sector completo y no solo el top 10.",
    },
    "Top 10 % del agro": {
        "tipo": "KRI", "forma": "Proporción",
        "pregunta": "¿Qué tan concentrado está el sector? Parte del agro que hacen las 10 primeras.",
        "como": "Exportación de todas menos RESTO ÷ exportación total.",
        "porque": ("La concentración es un resultado de todo el sector: si sube, pocas empresas pesan más y el riesgo de "
                   "que el país dependa de ellas también."),
    },
    "Líder del año": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "¿Qué empresa ocupó el puesto 1?",
        "como": "La empresa cuyo rango es 1 en el año elegido.",
        "porque": "Respuesta directa para la tarjeta, sin obligar a buscar en la tabla.",
    },
    "Total agro empresas millones US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "Total del sector según el cuadro de empresas.",
        "como": "Exportación empresa millones US$ sin filtro de empresa.",
        "porque": "Denominador visible: permite comprobar a mano cualquier participación.",
    },
    "Exportación empresa a destino millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto exportó la empresa a cada país?",
        "como": "Suma del cuadro «principales exportadores no tradicionales por país» ÷ 1 000 000.",
        "porque": ("Es el único cruce oficial empresa × destino. Incluye todos los sectores, por eso el tablero filtra las "
                   "empresas que alguna vez estuvieron en el ranking agro (es_agro)."),
        "trampa": "Una empresa agro puede exportar también otros productos a ese país: es una aproximación, no solo agro.",
    },
    # --- 5 Mercados ---
    "Exportación a destino millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto compró cada país de los cultivos elegidos?",
        "como": "Suma del cuadro «principales subpartidas no tradicionales por país» ÷ 1 000 000.",
        "porque": "Permite ver la dependencia de un mercado por cultivo (p. ej. cuánto de la palta va a Europa).",
        "trampa": ("SUNAT publica solo las principales subpartidas de cada país: la suma no llega al total agro. Sirve para "
                   "comparar destinos entre sí, no para cuadrar con el total."),
    },
    "Participación destino %": {
        "tipo": "RI", "forma": "Proporción",
        "pregunta": "¿Qué parte de lo exportado fue a cada país?",
        "como": "Venta al país ÷ venta a todos los países (ALL sobre d_pais).",
        "porque": "Mide la concentración de mercados: depender de uno solo expone a sus aranceles y a su demanda.",
    },
    "Países de destino": {
        "tipo": "RI", "forma": "Conteo",
        "pregunta": "¿A cuántos países se vendió?",
        "como": "Conteo de países distintos con valor mayor que cero.",
        "porque": "La diversificación es un resultado del sector; más destinos, menos riesgo de un solo mercado.",
    },
    "Principal destino": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "País que más compró y su parte («<país> · <n> %»).",
        "como": "TOPN 1 por venta al destino, con su participación.",
        "porque": "Responde en una línea la pregunta más frecuente sobre mercados.",
    },
    # --- 6 Piura (Paita) ---
    "Paita total millones US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "¿Cuánto se exportó por la aduana de Paita en el año, de todos los sectores?",
        "como": "Valor FOB de la aduana PAITA, fila anual (trimestre 0) ÷ 1 000 000.",
        "porque": ("Paita es el puerto de Piura y la mejor cifra oficial disponible para la región. El cuadro trae el año "
                   "y los trimestres; se usa solo la fila anual para no contar dos veces."),
        "trampa": ("Paita no es igual a Piura: por Paita sale carga de Tumbes, Lambayeque o Cajamarca, y fruta de Piura "
                   "puede salir por el Callao. Además incluye pesca y minería."),
    },
    "Paita trimestral millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cómo se reparte el año de Paita por trimestre?",
        "como": "Valor FOB de PAITA en las filas de trimestre 1 a 4.",
        "porque": ("Muestra la estacionalidad del puerto: en 2025 el cuarto trimestre (campaña de uva) sumó 2 059 de "
                   "5 283 M, casi el 40 %, y el primero fue el más bajo."),
    },
    "Peso de Paita en el Perú %": {
        "tipo": "KRI", "forma": "Proporción",
        "pregunta": "¿Qué parte de toda la exportación peruana sale por Paita?",
        "como": "Paita anual ÷ todas las aduanas, anual.",
        "porque": "Pone a Piura en escala nacional con un dato oficial y comparable entre años.",
    },
    "Paita agro millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto de los principales productos agro sale por Paita?",
        "como": "Suma del cuadro «principales productos por aduana», aduana PAITA ÷ 1 000 000.",
        "porque": "Acerca la cifra de Paita al agro: separa uva, mango o banano de la pesca y otros sectores.",
        "trampa": "Son los principales productos de la aduana, no todos: es un piso, no el total agro de Paita.",
    },
    "Piura región fruta fresca": {
        "tipo": "KRI", "forma": "Texto",
        "pregunta": "¿Cuánta fruta fresca exportó la región Piura y en qué puesto quedó?",
        "como": "Valor y puesto de Piura en la tabla regional de CIEN-ADEX (fuente secundaria, D-010).",
        "porque": ("Es el único dato público por región de origen (no por aduana). Se muestra tal cual lo publica la fuente "
                   "y solo para los años que publica; los demás años dicen «sin dato público»."),
    },
    # --- 7 Ranking por cultivo (D-010) ---
    "Ranking millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto exportó cada empresa del top 10 de un cultivo?",
        "como": "Valor FOB publicado por Redagrícola / Fresh Fruit Perú ÷ 1 000 000.",
        "porque": ("SUNAT no publica empresa × cultivo; esta fuente secundaria sí, con base en las declaraciones de "
                   "aduanas. Se transcribe a mano y se valida contra las sumas que imprime la propia fuente."),
    },
    "Ranking año anterior millones US$": {
        "tipo": "Cálculo", "forma": "Suma",
        "pregunta": "Venta de la empresa en el cultivo el año anterior, según la misma fuente.",
        "como": "Valor FOB del año anterior publicado ÷ 1 000 000.",
        "porque": "Base de la variación; viene de la misma publicación para que ambos años usen el mismo criterio.",
    },
    "Ranking variación %": {
        "tipo": "RI", "forma": "Variación",
        "pregunta": "¿Cuánto creció la empresa (o el top 10) en ese cultivo?",
        "como": "(Σ valor − Σ valor anterior) ÷ Σ valor anterior.",
        "porque": ("Cociente de sumas: para el top 10 da el crecimiento conjunto ponderado por tamaño, no el promedio de "
                   "las variaciones (que inflaría a una empresa pequeña que duplicó ventas)."),
        "trampa": "Una empresa nueva en el top 10 no tiene año anterior: aporta valor pero no base.",
    },
    "Ranking toneladas": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuántas toneladas exportó cada empresa en el cultivo?",
        "como": "Volumen publicado (kg) ÷ 1 000.",
        "porque": "Junto al valor permite ver quién vende más caro y quién más volumen.",
    },
    "Ranking precio US$/kg": {
        "tipo": "RI", "forma": "Razón",
        "pregunta": "¿A cuánto vendió cada empresa el kilo de ese cultivo?",
        "como": "Σ valor ÷ Σ kilos de la misma fuente.",
        "porque": "Mismo criterio que Precio US$/kg: cociente de sumas, nunca promedio de precios.",
        "trampa": "Diferencias de precio entre empresas mezclan variedad, calibre, destino y fecha de venta.",
    },
    "Ranking % del cultivo": {
        "tipo": "RI", "forma": "Proporción",
        "pregunta": "¿Qué parte del cultivo exportó la empresa?",
        "como": "Valor de la empresa ÷ total del cultivo publicado por la MISMA fuente (calculado en el ETL).",
        "porque": ("Los totales de Redagrícola no son los de SUNAT (mango 2023: 408 frente a 255 M). Dividir entre el total "
                   "de SUNAT mezclaría dos criterios y daría porcentajes falsos; por eso numerador y denominador salen "
                   "de la misma publicación (D-010)."),
    },
    "Total del cultivo millones US$": {
        "tipo": "KRI", "forma": "Suma",
        "pregunta": "¿Cuánto exportó el cultivo en total, según la fuente del ranking?",
        "como": "Total del cultivo publicado por Redagrícola ÷ 1 000 000.",
        "porque": "Denominador visible del % de cada empresa, para que se pueda comprobar a mano.",
    },
    "Líder del cultivo": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Empresa en el puesto 1 del cultivo y su parte («Camposol · 14 %»).",
        "como": "Empresa con puesto 1 y su % del cultivo; pide elegir un cultivo si hay varios.",
        "porque": "Un líder solo tiene sentido dentro de un cultivo: sumar puestos de varios cultivos no significa nada.",
    },
    "Cambio de puesto": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "¿Subió, bajó o entró nueva la empresa al top 10?",
        "como": "Puesto anterior − puesto actual: ▲ n si subió, ▼ n si bajó, «nuevo» si no estaba.",
        "porque": "El movimiento en el ranking cuenta más que el puesto solo: muestra quién gana terreno.",
    },
    "Año del ranking": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "Años que compara el ranking («2023 vs 2022»).",
        "como": "Año del ranking y el anterior.",
        "porque": "Deja claro que el ranking por cultivo no es del año en curso (la fuente es de 2024).",
    },
    "Top fruta fresca millones US$": {
        "tipo": "RI", "forma": "Suma",
        "pregunta": "¿Cuánto exportaron de fruta fresca las 5 mayores empresas en 2024 y 2025?",
        "como": "Valor publicado por CIEN-ADEX (ya en millones).",
        "porque": "Actualiza el ranking a 2024–2025, aunque sin abrirlo por cultivo, que la fuente no publica.",
    },
    "Producto principal": {
        "tipo": "Formato", "forma": "Texto",
        "pregunta": "¿Qué fruta vende sobre todo cada empresa del top 5 y cuánto pesa en sus ventas?",
        "como": "Producto principal y su % publicado por CIEN-ADEX.",
        "porque": "Da el cruce empresa × cultivo más reciente que existe en fuente pública, aunque sea parcial.",
    },
}


def tipo_de(nombre: str) -> str:
    return FICHAS[nombre]["tipo"]


def descripcion(nombre: str) -> str:
    """Texto corto para Power BI (se ve al pasar el mouse por la medida)."""
    f = FICHAS[nombre]
    return f"[{f['tipo']} · {f['forma']}] {f['pregunta']} {f['como']}"
