"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Icono } from "./Piezas";

export const PAGINAS = [
  { href: "/", texto: "Cultivos", icono: "hoja" },
  { href: "/mercados/", texto: "Mercados", icono: "globo" },
  { href: "/empresas/", texto: "Empresas", icono: "empresa" },
  { href: "/ranking/", texto: "Ranking por cultivo", icono: "medalla" },
  { href: "/piura/", texto: "Piura (Paita)", icono: "puerto" },
  { href: "/indicadores/", texto: "Indicadores", icono: "registro" },
  { href: "/metodologia/", texto: "Metodología", icono: "balanza" },
];

export default function Navegacion() {
  const ruta = usePathname();
  const activa = (h: string) => (h === "/" ? ruta === "/" : ruta.startsWith(h.slice(0, -1)));
  return (
    <nav className="pestanas" aria-label="Páginas del tablero">
      {PAGINAS.map((p) => (
        <Link key={p.href} prefetch={false} href={p.href} className="pill" aria-current={activa(p.href) ? "page" : undefined}>
          <Icono nombre={p.icono} tam={16} /> {p.texto}
        </Link>
      ))}
    </nav>
  );
}
