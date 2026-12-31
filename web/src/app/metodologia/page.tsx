import type { Metadata } from "next";
import { CabeceraPagina } from "@/components/Piezas";

export const metadata: Metadata = {
  title: "Metodología y límites",
  description: "De la fuente al tablero: fuentes, proceso de datos (ETL), calidad, modelo en estrella, diseño y lo que el tablero no dice.",
};

const REPO = "https://github.com/RONALDCRUZ99/analisis-agroexportaciones-peru";
const DOC = (f: string) => `${REPO}/blob/main/docs/${f}`;

const PASOS = [
  ["Extraer", "etl.extraer · etl.mensual · etl.bcrp", "Descarga los anuarios de SUNAT (16 ediciones), los cuadros G7 y G9 y la serie del BCRP. Encuentra cada cuadro por su título, porque la numeración cambia entre ediciones. Cada archivo queda registrado con su URL y su huella SHA-256."],
  ["Leer", "etl.leer", "Convierte cada cuadro de Excel en una tabla larga (edición, grupo, rango, elemento, año, valor). Se guía por el patrón del cuadro (cabecera con dos años, filas Total y RESTO) y no por posiciones fijas."],
  ["Unificar empresas", "etl.empresas", "SUNAT publica la razón social, no el RUC. Dos reglas objetivas: mismo nombre normalizado, o puente entre ediciones (mismo valor al centavo cuando un nombre reemplaza a otro). Personas naturales: un único código sin nombre (Ley 29733)."],
  ["Clasificar productos", "etl.productos", "Cada subpartida de 10 dígitos pasa a un cultivo y una presentación por el prefijo del Sistema Armonizado más largo que coincide: el mango fresco, congelado y en conserva suman al mango."],
  ["Capa oro", "etl.oro · etl.secundarias", "Modelo en estrella listo para Power BI y para este tablero. Cada año sale de su propia edición. Las fuentes secundarias se validan contra las sumas que imprime la propia fuente."],
  ["Calidad", "etl.calidad · pytest", "En cada cuadro, la suma de filas es igual al total de SUNAT (10 472 grupos, ninguno fuera); las ediciones no se contradicen; 99,85 % de consistencia de empresas. Si algo falla, no se publica."],
];

export default function Metodologia() {
  return (
    <>
      <CabeceraPagina titulo="Metodología y límites" icono="balanza"
        subtitulo="Cómo se consiguen, limpian, validan, modelan y muestran los datos, y por qué se decidió así. El detalle completo está en la documentación del repositorio." />
      <section className="prosa">
        <h2>Fuentes</h2>
        <div className="tabla-desliza">
          <table>
            <thead><tr><th scope="col">Fuente</th><th scope="col">Qué aporta</th><th scope="col">Frecuencia</th></tr></thead>
            <tbody>
              <tr><th scope="row">SUNAT · Anuario de Comercio Exterior</th><td>Empresas por sector, productos, países y aduanas (2009–2025)</td><td>Anual</td></tr>
              <tr><th scope="row">SUNAT · cuadro G7</th><td>Valor FOB por mes desde 2005 hasta el último mes cerrado: las campañas</td><td>Mensual</td></tr>
              <tr><th scope="row">SUNAT · cuadro G9</th><td>Todas las subpartidas con peso neto: el precio por kilo</td><td>Anual</td></tr>
              <tr><th scope="row">BCRP · BCRPData</th><td>Agroexportación no tradicional mensual: contraste oficial</td><td>Mensual</td></tr>
              <tr><th scope="row">Redagrícola / Fresh Fruit Perú</th><td>Top 10 de empresas en 6 frutas frescas, 2023 vs 2022</td><td>Por edición</td></tr>
              <tr><th scope="row">CIEN-ADEX</th><td>Top 5 de fruta fresca 2024–2025 y fruta fresca por región</td><td>Por edición</td></tr>
            </tbody>
          </table>
        </div>
        <p>
          Solo fuentes públicas, citadas y con fecha de corte. El ETL se identifica con su propio nombre ante cada servidor y nunca suplanta a un navegador. Se
          descartó Aduanet, que tiene CAPTCHA; por eso el cruce empresa × cultivo viene de fuentes secundarias, transcritas a mano y validadas.
        </p>

        <h2>Proceso de datos (ETL)</h2>
        <p>Tres capas: <strong>bronce</strong> (el archivo tal cual llega), <strong>plata</strong> (tablas limpias) y <strong>oro</strong> (tablas listas para el tablero). Solo la capa oro va a git.</p>
        <ol className="pasos">
          {PASOS.map(([t, m, d]) => <li key={t}><b>{t}</b> <code>{m}</code><span>{d}</span></li>)}
        </ol>
        <p>GitHub Actions corre todo el día 20 de cada mes. Power BI lee la capa oro desde GitHub con «Actualizar»; este tablero se vuelve a compilar con cada cambio y, antes de publicarse, pasa la prueba de paridad: más de 130 comprobaciones contra un cálculo independiente y las cifras de control revisadas en Power BI.</p>

        <h2>Modelo y medidas</h2>
        <p>
          Modelo en estrella: las tablas de hechos (cifras) al centro y las dimensiones (cultivo, producto, país, empresa, aduana, año, mes) alrededor, con
          relaciones de uno a muchos en un solo sentido. Las tablas del ranking secundario no se relacionan con los cultivos de SUNAT, a propósito: sus totales
          son otros y no deben sumarse. Las 47 medidas tienen su <a href="/indicadores/">ficha</a>.
        </p>

        <h2>Diseño</h2>
        <ul>
          <li>Cada página dice de dónde salen sus datos y qué no cubre, en el subtítulo.</li>
          <li>Filtros en una fila arriba; tarjetas de resumen; luego el detalle. El filtro de cultivos arranca con uva, arándano, palta y mango.</li>
          <li>Un color fijo por cultivo, el mismo en todas las páginas, comprobado para daltonismo. Los demás cultivos elegidos se agrupan en gris.</li>
          <li>La variación lleva siempre ▲/▼ y el número, no solo color. Cada gráfico tiene su «Ver tabla».</li>
          <li>Íconos propios con el trazo de los artículos de rcruzh.com.</li>
        </ul>

        <h2>Lo que el tablero no dice</h2>
        <ul>
          <li><strong>Empresa × cultivo</strong>: solo 6 frutas frescas en 2023 y un top 5 de fruta fresca en 2024–2025. Para lo demás, el dato no es público.</li>
          <li><strong>Región de origen</strong>: SUNAT trae aduanas, no regiones; Paita no es Piura. No se deduce la región de ninguna empresa.</li>
          <li><strong>Precio y volumen del año en curso</strong>: llegan al cerrar el año (cuadro G9).</li>
          <li><strong>Destinos</strong>: SUNAT publica las principales subpartidas por país; la suma no llega al total.</li>
          <li><strong>Dólares corrientes</strong>: no se ajustan por inflación.</li>
        </ul>

        <h2>Documentación completa</h2>
        <ul>
          <li><a href={DOC("METODOLOGIA.md")} rel="noopener">Metodología</a>: diagramas del ETL y del modelo, reglas de calidad y diseño.</li>
          <li><a href={DOC("INDICADORES.md")} rel="noopener">Fichas de indicadores</a> · <a href={DOC("DICCIONARIO.md")} rel="noopener">Diccionario de datos</a> · <a href={DOC("CALIDAD.md")} rel="noopener">Calidad</a> · <a href={DOC("DECISIONES.md")} rel="noopener">Decisiones</a></li>
          <li><a href={REPO} rel="noopener">Repositorio</a> con el ETL en Python, el proyecto de Power BI (PBIP) y este tablero.</li>
        </ul>
      </section>
    </>
  );
}
