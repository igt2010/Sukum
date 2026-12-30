# Sukum

Web de una sola página para Sukum: marca, diario **Sukum 7**, recursos gratuitos, creadoras y newsletter. Sitio **estático** (HTML + CSS + JavaScript nativo), sin dependencias ni compilación.

## Estructura

```
index.html            Página principal (one-page)
ritual-de-luz.html    Vista previa del formulario de una guía (sin enlazar)
styles.css            Sistema visual responsive
scripts/site.js       Menú móvil, enlace activo y diálogo de recursos
aviso-legal.html      Borrador de aviso legal
privacidad.html       Borrador de política de privacidad
cookies.html          Borrador de política de cookies
tests/test_site.py    Contrato automático del sitio
audio/                MP3 de meditaciones (conservados, NO enlazados)
docs/superpowers/     Especificación y plan del rediseño
```

## Secciones

Los enlaces del menú saltan a estas secciones (`id`):

| Menú | `id` | Contenido |
|---|---|---|
| Sukum | `inicio` | Portada |
| — | `filosofia` | Nuestra filosofía y tres pilares |
| El diario | `diario` | Sukum 7 y enlace a Amazon |
| Recursos gratuitos | `recursos` | Tres guías |
| Nosotras | `nosotras` | Las creadoras |
| Contacto | `contacto` | Newsletter y correo |

## Ver la web en local

```bash
python -m http.server 8000
```

Visita http://localhost:8000. Los cambios se ven al recargar.

## Pruebas

```bash
python -m unittest tests.test_site -v
node --check scripts/site.js
```

## Sustituir el contenido provisional

- **Portada**: ya está en `images/portada.jpg` (1024×457). Para más nitidez en pantallas grandes, sustitúyela por una versión de al menos 1800 px de ancho con el mismo nombre.
- **Diario**: reemplaza `.journal-visual` por una fotografía real del diario abierto.
- **Creadoras**: la fotografía conjunta está en `images/creadoras-sukum.jpg` (1024×768, formato 4:3). La presentación conjunta de ambas está en `.creators-content`.
- **Portadas de las guías**: sustituye cada `.resource-cover` por la portada definitiva.
- Usa WebP o AVIF, indica `width` y `height` y escribe un `alt` descriptivo.

## Newsletter con Brevo

El formulario de Contacto (`#sib-form` en `index.html`) envía el correo al formulario público de Brevo. El script de Brevo (`sibforms.com`) valida los campos y muestra los mensajes en la misma página; conserva las clases e identificadores `sib-*`, `form__entry` y `entry__error` que utiliza.

- La casilla de consentimiento es obligatoria y la comprueba el script de Brevo en el navegador. No tiene atributo `name`, así que Brevo no la guarda. Para registrar el consentimiento en Brevo, añade allí el campo de consentimiento y traslada su `name` a la casilla.
- **Nunca** pongas una clave API privada en el HTML ni en el JavaScript.
- Completa y haz revisar `privacidad.html` y `cookies.html` antes de publicar el formulario.
- Comprueba el correo de confirmación, el alta en la lista y la baja.

### Recursos gratuitos (pendiente)

Los botones `data-resource-open` abren un aviso de «próximamente» y no recogen datos. Para activarlos, crea en Brevo los formularios de cada guía, sustituye esos botones y ajusta `scripts/site.js`. El consentimiento de la newsletter debe ser independiente de descargar una guía.

`ritual-de-luz.html` es una vista previa del formulario de Brevo para una de las guías Ritual de Luz. Va en una página propia porque el script de Brevo solo maneja un formulario por página. Sigue el mismo patrón que la newsletter, no está enlazada desde la web y lleva `noindex`. Antes de activarla:

- Confirma a qué guía corresponde y ajusta el título, la descripción y el nombre del archivo.
- Configura en Brevo la lista, la entrega del PDF y los textos del formulario y de los correos. Si cambias allí los mensajes de éxito o de error, cópialos también en la página.
- Actualiza `privacidad.html` y `cookies.html`, que todavía no contemplan la entrega de guías.
- Sustituye el botón de esa guía en `index.html` por un enlace, quita `noindex` y adapta las pruebas.

## Antes del lanzamiento definitivo

- Las tres páginas legales son **borradores**: faltan titular, NIF/CIF, domicilio y revisión profesional.
- Confirma que `info@sukum.es` existe y funciona.
- Si no quieres que Google Fonts se cargue desde Google, aloja las tipografías en el propio sitio.

## Meditaciones guiadas

Por ahora no se muestran. Los MP3 siguen en `audio/` y `scripts/gen_test_audio.py` puede regenerarlos, pero no hay ninguna sección ni enlace que los exponga.

## Despliegue

### Desarrollo

Sirve la carpeta con `python -m http.server 8000` (o `npx serve .`).

### Producción (GitHub Pages)

La rama `main` se publica automáticamente en https://www.sukum.es (dominio personalizado; también responde en https://igt2010.github.io/Sukum/). Cada `git push` a `main` actualiza la web en uno o dos minutos.

**No borres ni modifiques el archivo `CNAME`** de la raíz (contiene `www.sukum.es`): si desaparece, GitHub Pages deja de servir el dominio personalizado.

**Versión de los recursos.** GitHub Pages hace que los navegadores guarden cada archivo unos 10 minutos. Para que nadie vea el HTML nuevo con un CSS antiguo, `styles.css` y `scripts/site.js` se enlazan con `?v=AAAAMMDD-N` en todas las páginas HTML que los usan. **Cada vez que cambies `styles.css` o `site.js`, sube ese número en todas las páginas** (el test `test_assets_are_versioned...` comprueba que coincidan).

Otras opciones válidas: Netlify o Cloudflare Pages (sin comando de compilación, directorio de publicación `.`) o cualquier servidor que sirva archivos estáticos.

## Referencias privadas

`diario.pdf` y `diario.pdf.pdf` están en `.gitignore` y no deben subirse nunca.
