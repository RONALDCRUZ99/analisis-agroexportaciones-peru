// Lectura en la compilación (páginas estáticas): base, fichas e íconos.
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { Base, Iconos, Indicadores } from "./tipos";

const leer = async <T>(n: string) => JSON.parse(await readFile(join(process.cwd(), "public", "datos", `${n}.json`), "utf8")) as T;
export const leerBase = () => leer<Base>("base");
export const leerIndicadores = () => leer<Indicadores>("indicadores");
export const leerIconos = () => leer<Iconos>("iconos");
