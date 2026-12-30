# Sukum

Web de una sola página para Sukum: marca, diario **Sukum 7**, recursos gratuitos, creadoras y newsletter. Sitio **estático** (HTML + CSS + JavaScript nativo), sin dependencias ni compilación.

## Estructura

```
index.html            Página principal (one-page)
ritual-de-luz-mananas.html  Formulario de la guía Ritual de Luz · Mañanas
ritual-de-luz-noches.html   Formulario de la guía Ritual de Luz · Noches
soplo-de-luz.html     Formulario de la guía Soplo de Luz
styles.css            Sistema visual responsive
scripts/site.js       Menú móvil y enlace activo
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
- **Creadoras**: la fotografía conjunta está en `images/creadoras-sukum.jpg` (1024×774, formato cercano a 4:3). La presentación conjunta de ambas está en `.creators-content`.
- **Portadas de las guías**: sustituye cada `.resource-cover` por la portada definitiva.
- Usa WebP o AVIF, indica `width` y `height` y escribe un `alt` descriptivo.

## Newsletter con Brevo

El formulario de Contacto (`#sib-form` en `index.html`) envía el correo al formulario público de Brevo. El script de Brevo (`sibforms.com`) valida los campos y muestra los mensajes en la misma página; conserva las clases e identificadores `sib-*`, `form__entry` y `entry__error` que utiliza.

- La casilla de consentimiento es obligatoria y la comprueba el script de Brevo en el navegador. No tiene atributo `name`, así que Brevo no la guarda. Para registrar el consentimiento en Brevo, añade allí el campo de consentimiento y traslada su `name` a la casilla.
- **Nunca** pongas una clave API privada en el HTML ni en el JavaScript.
- Completa y haz revisar `privacidad.html` y `cookies.html` antes de publicar el formulario.
- Comprueba el correo de confirmación, el alta en la lista y la baja.

### Recursos gratuitos

Cada botón «Quiero esta guía» lleva a la página de su guía (`ritual-de-luz-mananas.html`, `ritual-de-luz-noches.html` y `soplo-de-luz.html`), cada una con su propio formulario de Brevo. Cada guía necesita una página propia porque el script de Brevo solo maneja un formulario por página. Siguen el mismo patrón que la newsletter, incluida la casilla de consentimiento que solo se comprueba en el navegador.

- Los mensajes de éxito y de error están escritos en cada página. Si cambian en Brevo, actualízalos también aquí. En `soplo-de-luz.html` el mensaje de éxito sustituye al genérico de suscripción que traía Brevo.
- En Brevo, cada formulario debe ir a una lista propia de la guía, separada de la newsletter, y tener configurada la entrega del PDF. `privacidad.html` afirma que solicitar una guía no suscribe a la newsletter.
- Para añadir otra guía, crea su formulario en Brevo y una página como estas, enlázala desde `index.html` y añádela a `GUIDES` en las pruebas.
- El consentimiento de la newsletter debe ser independiente de descargar una guía.

## Antes del lanzamiento definitivo

- Las tres páginas legales son **borradores**: faltan titular, NIF/CIF, domicilio, el plazo de conservación para quien solo pide una guía y revisión profesional.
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
