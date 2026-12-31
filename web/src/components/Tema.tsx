"use client";
// Claro/oscuro. El script de layout.tsx fija data-theme antes del primer pintado; aquí se alterna y se recuerda.
import { useSyncExternalStore } from "react";

function suscribir(cb: () => void) {
  const obs = new MutationObserver(cb);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  return () => obs.disconnect();
}

export default function Tema() {
  const tema = useSyncExternalStore(suscribir, () => document.documentElement.dataset.theme ?? "light", () => "light");
  const cambiar = () => {
    const nuevo = tema === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = nuevo;
    try { localStorage.setItem("agro:tema", nuevo); } catch { /* solo dura la visita */ }
  };
  return (
    <button type="button" className="tema" onClick={cambiar} aria-label={tema === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro"}>
      <span aria-hidden="true">{tema === "dark" ? "☀" : "☾"}</span>
    </button>
  );
}
