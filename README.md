# nodit.mx — sitio web de Nodit

- `site/`: sitio de vista previa (HTML estático), listo para publicar en Cloudflare Pages o GitHub Pages. Incluye etiquetas de sección para revisión y `noindex`.
- `design-source/`: páginas del lienzo de diseño (.dc.html) de las que se genera el sitio.
- `tools/build_preview.py`: convierte `design-source/` en `site/`.

Siguiente etapa: migrar a Astro con formulario funcional (Cloudflare + Turnstile).
