# Tablero web · Agroexportaciones del Perú

Sitio estático (Next.js 16, `output: "export"`) con las mismas 5 páginas del Power BI, más las fichas de indicadores y la
metodología. Se publica sin cuenta de Power BI: «Publicar en la web» exige una cuenta de trabajo o estudiante.

```bash
npm install
npm run dev        # http://localhost:3300 (prepara public/datos antes de arrancar)
npm run paridad    # compara el motor web con un cálculo independiente y las cifras de control
npm run build      # prepara datos + paridad + genera out/ (si la paridad falla, no compila)
```

- `scripts/preparar-datos.mjs`: lee la capa oro (`../data/public/oro`), agrega por cultivo y escribe `public/datos/`
  (un JSON por página) y `src/lib/glifos.ts` (íconos de `powerbi/iconos.py`). Ambos fuera de git.
- `src/lib/motor.ts`: cada medida DAX de `powerbi/generar_medidas.py` repetida en TypeScript, con la misma lógica de filtros.
- `scripts/paridad.ts`: más de 130 comprobaciones; corre con Node ≥ 22.18 (quita los tipos de TypeScript sin compilar).
- Colores por cultivo validados para daltonismo (claro y oscuro); solo los 4 principales tienen color propio, los demás
  cultivos elegidos se agrupan en gris. Cada gráfico tiene «Ver tabla».
- Despliegue: Vercel, *Root Directory* = `web`. Cabeceras de seguridad en `vercel.json`.
