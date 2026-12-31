import type { Metadata } from "next";
import { Fragment, type ReactNode } from "react";
import { CabeceraPagina } from "@/components/Piezas";
import { slug } from "@/lib/formato";
import { leerIndicadores } from "@/lib/servidor";

export const metadata: Metadata = {
  title: "Fichas de indicadores",
  description: "Las 47 medidas del tablero: tipo de indicador (KRI, RI), fórmula en palabras y en DAX, y por qué se calcula así.",
};

/** *cursiva* de las fichas (sin HTML: el texto se escapa). */
function Rico({ t }: { t: string }): ReactNode {
  return t.split(/(\*[^*]+\*)/g).map((p, i) => (p.startsWith("*") && p.endsWith("*") ? <em key={i}>{p.slice(1, -1)}</em> : <Fragment key={i}>{p}</Fragment>));
}

const PARMENTER = [
  { k: "KRI", n: "Indicador clave de resultado", d: "El resultado acumulado de muchas acciones: dice si la estrategia funcionó.", f: "Mensual a anual", aqui: true },
  { k: "RI", n: "Indicador de resultado", d: "Lo que lograron varios equipos juntos, sin mostrar qué aportó cada uno.", f: "Semanal a mensual", aqui: true },
  { k: "PI", n: "Indicador de desempeño", d: "Lo que un equipo concreto debe ejecutar.", f: "Diaria a semanal", aqui: false },
  { k: "KPI", n: "Indicador clave de desempeño", d: "Un PI que mide un factor crítico de éxito y sigue la alta dirección.", f: "Diaria o en tiempo real", aqui: false },
];

export default async function Indicadores() {
  const { medidas } = await leerIndicadores();
  const carpetas = [...new Set(medidas.map((m) => m.carpeta))];
  const cuenta = (t: string) => medidas.filter((m) => m.tipo === t).length;
  return (
    <>
      <CabeceraPagina titulo="Fichas de indicadores" icono="registro"
        subtitulo={`Las ${medidas.length} medidas del tablero, con su tipo, su fórmula y por qué se calculan así. Es el mismo texto que Power BI muestra al pasar el mouse sobre cada medida.`} />

      <section className="prosa">
        <h2>Qué tipo de indicador es cada cifra</h2>
        <p>
          Uso la clasificación de David Parmenter (<em>Key Performance Indicators</em>, 4.ª ed., Wiley, 2019), la misma de los artículos{" "}
          <a href="https://rcruzh.com/articulos/como-armar-un-buen-kpi" rel="noopener">Cómo armar un buen KPI</a> e{" "}
          <a href="https://rcruzh.com/articulos/idioma-de-una-agroexportadora" rel="noopener">Idioma de una agroexportadora</a>.
        </p>
        <div className="tabla-desliza">
          <table>
            <thead><tr><th scope="col">Tipo</th><th scope="col">Qué es</th><th scope="col">Frecuencia típica</th><th scope="col" className="n">En este tablero</th></tr></thead>
            <tbody>
              {PARMENTER.map((p) => (
                <tr key={p.k}><th scope="row"><span className="tipo">{p.k}</span> {p.n}</th><td>{p.d}</td><td>{p.f}</td><td className="n">{p.aqui ? cuenta(p.k) : 0}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <h3>Por qué aquí no hay PI ni KPI</h3>
        <p>
          Este tablero mira el <strong>mercado</strong>, todo el sector exportador, y no una empresa. Ningún equipo ejecuta directamente «la exportación de
          uva del Perú»: es el resultado de cientos de empresas, del clima y de los mercados. Por eso sus cifras son KRI (cómo le fue al sector) o RI (cómo le fue
          a un cultivo, un destino o un grupo de empresas).
        </p>
        <p>
          Una agroexportadora los usa como <strong>referencia</strong> para leer sus propios KPI. Por ejemplo, si el precio por kilo de su uva cae y el del país
          sube, el problema es de la empresa; si caen ambos, es el mercado. Sus KPI, como los kilos embarcados a tiempo cada semana, se miden con sus propios datos.
        </p>
        <p>Además hay medidas <strong>Cálculo</strong> ({cuenta("Cálculo")}), auxiliares que otras usan, y <strong>Formato</strong> ({cuenta("Formato")}): texto, color o imagen para mostrar otra medida.</p>
        <h3>Tres reglas que atraviesan todas las fórmulas</h3>
        <ol>
          <li><strong>Mismo periodo.</strong> En el año en curso se compara enero–último mes con el mismo tramo del año anterior, nunca con el año completo.</li>
          <li><strong>Cociente de sumas, nunca promedio de razones.</strong> El precio por kilo es Σ US$ ÷ Σ kg: un producto que vende más pesa más.</li>
          <li><strong>Numerador y denominador de la misma fuente.</strong> El % de una empresa en un cultivo usa el total de Redagrícola, no el de SUNAT.</li>
        </ol>
        <nav className="indice" aria-label="Carpetas de medidas">
          {carpetas.map((c) => <a key={c} className="pill chica" href={`#${slug(c)}`}>{c.replace(/^\d+ /, "")}</a>)}
        </nav>
      </section>

      {carpetas.map((c) => (
        <section key={c} id={slug(c)} className="carpeta">
          <h2>{c.replace(/^\d+ /, "")}</h2>
          <div className="lista-fichas">
            {medidas.filter((m) => m.carpeta === c).map((m) => (
              <article key={m.nombre} id={slug(m.nombre)} className="ficha">
                <header>
                  <h3>{m.nombre}</h3>
                  <span className={`tipo t-${slug(m.tipo)}`}>{m.tipo}</span>
                  <span className="forma">{m.forma}</span>
                </header>
                <p className="pregunta"><Rico t={m.pregunta} /></p>
                <dl>
                  <dt>Fórmula</dt><dd><Rico t={m.como} /></dd>
                  <dt>Por qué así</dt><dd><Rico t={m.porque} /></dd>
                  {m.trampa && <><dt>Trampa</dt><dd><Rico t={m.trampa} /></dd></>}
                  {m.contrapeso && <><dt>Contrapeso</dt><dd><Rico t={m.contrapeso} /></dd></>}
                </dl>
                <details>
                  <summary>DAX</summary>
                  <pre><code>{`${m.nombre} =\n${m.dax}`}</code></pre>
                </details>
              </article>
            ))}
          </div>
        </section>
      ))}
    </>
  );
}
