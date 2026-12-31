// Formatos de número como en Power BI (en-US: coma de miles y punto decimal, igual que los cuadros de SUNAT).
const nf = (dec: number) => new Intl.NumberFormat("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
const F = [nf(0), nf(1), nf(2)];

export const num = (x: number | null | undefined, dec = 1) => (x == null || Number.isNaN(x) ? "—" : F[dec].format(x));
export const pct = (x: number | null | undefined, dec = 1) => (x == null ? "—" : `${F[dec].format(x * 100)} %`);
/** «Variación texto»: flecha según el signo + valor absoluto (la flecha no depende del color). */
export const varTexto = (x: number | null | undefined) => (x == null ? "—" : `${x >= 0 ? "▲" : "▼"} ${F[1].format(Math.abs(x) * 100)} %`);

export const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"];
const MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre", "octubre", "noviembre", "diciembre"];
export const mesLargo = (m: number) => MESES_LARGOS[m - 1];

/** «Periodo»: «Año 2025» si está completo; «Ene–set 2026» si no. */
export const periodo = (anio: number, mes: number | null) => (mes == null ? "—" : mes === 12 ? `Año ${anio}` : `Ene–${MESES[mes - 1]} ${anio}`);

/** Nombre de país de SUNAT (MAYÚSCULAS sin tildes) a forma legible. */
export const titulo = (s: string) => s.toLowerCase().replace(/(^|[\s(-])(\p{L})/gu, (_, a, b) => a + b.toUpperCase());

export const slug = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

// SUNAT publica los países en MAYÚSCULAS y sin tildes: se devuelven solo para mostrar (los datos no cambian).
const TILDES: Record<string, string> = {
  Espana: "España", Mexico: "México", Japon: "Japón", Paises: "Países", Canada: "Canadá", Panama: "Panamá", Belgica: "Bélgica",
  Arabes: "Árabes", Turquia: "Turquía", Sudafrica: "Sudáfrica", Republica: "República", Haiti: "Haití", Libano: "Líbano",
  Peru: "Perú", Taiwan: "Taiwán", Pakistan: "Pakistán", Iran: "Irán", Jordania: "Jordania", Rumania: "Rumania",
};
const PAISES: Record<string, string> = { "COREA (SUR), REPUBLICA DE": "Corea del Sur", "TAIWAN (FORMOSA)": "Taiwán" };
export const pais = (s: string) => PAISES[s] ?? titulo(s).replace(/\p{L}+/gu, (w) => TILDES[w] ?? w).replace(/ (De|Del|La|Las|Los|Y)\b/g, (m) => m.toLowerCase());
