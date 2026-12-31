"use client";
// Carga de public/datos/*.json en el navegador, una sola vez por archivo y visita.
import { useEffect, useState } from "react";

const cache = new Map<string, Promise<unknown>>();

export function cargar<T>(nombre: string): Promise<T> {
  if (!cache.has(nombre)) {
    cache.set(nombre, fetch(`/datos/${nombre}.json`).then((r) => {
      if (!r.ok) throw new Error(`No se pudo cargar ${nombre}`);
      return r.json();
    }));
  }
  return cache.get(nombre) as Promise<T>;
}

export function useDatos<T>(nombre: string): { datos: T | null; error: string | null } {
  const [estado, setEstado] = useState<{ datos: T | null; error: string | null }>({ datos: null, error: null });
  useEffect(() => {
    let vivo = true;
    cargar<T>(nombre).then((d) => vivo && setEstado({ datos: d, error: null }), (e: Error) => vivo && setEstado({ datos: null, error: e.message }));
    return () => { vivo = false; };
  }, [nombre]);
  return estado;
}
