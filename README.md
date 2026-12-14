# Rodrigo Alaya · Portafolio

Portafolio personal de **Rodrigo Alaya Cabrera**, Ingeniero de Software Full-Stack (Lima, Perú).

El inicio es un estudio 3D interactivo hecho con Three.js: cada objeto abre un proyecto. La laptop cuenta quién soy y muestra mi actividad de GitHub en vivo, y la lámpara cambia entre tema claro y oscuro.

**Sitio:** https://alaya1803.github.io/portafolio-alaya/ (español e inglés; `?lang=en` abre la versión en inglés)

## Tecnología

- HTML, CSS y JavaScript sin frameworks.
- Bilingüe: `js/i18n.js` traduce la página al inglés con un diccionario (clave = texto exacto en español).
- [Three.js](https://threejs.org/) r170 para el estudio 3D y la figura de Contacto.
- Modelos y escenas en Blender. La figura se optimizó con `src/blender/optimizar_para_web.py` y se comprimió con meshopt y WebP.
- Datos de GitHub desde la API pública (`api.github.com`), con una copia de respaldo si no responde.

## Estructura

```text
index.html            Página única
css/styles.css        Estilos (tema claro y oscuro)
js/main.js            Interacción: ventanas, skeletons, GitHub, scroll, tema
js/scene.js           Estudio 3D y avatar ya empaquetados (generado desde src/)
js/avatar-data.js     Copia del avatar para abrir la página con doble clic (file://)
src/                  Código fuente del estudio 3D y del avatar
src/blender/          Scripts de Blender usados para modelar y optimizar
assets/LOGOS/         Logos originales
assets/models/        Figura 3D (rodrigo-final.glb)
img/                  Capturas reales de los proyectos
refrencias/           CV en PDF
```

## Verlo en local

Abre `index.html` con doble clic, o sirve la carpeta para que todo funcione igual que en línea:

```bash
npx serve .
```

## Regenerar `js/scene.js`

Solo hace falta si cambias algo dentro de `src/`:

```bash
npm i three@0.170.0 esbuild
npx esbuild src/scene.js --bundle --minify --format=iife --target=es2020 --outfile=js/scene.js
```

## Publicar en GitHub Pages

1. Sube el repositorio a GitHub.
2. En **Settings → Pages**, elige **Deploy from a branch**, rama `main` y carpeta `/ (root)`.
3. En uno o dos minutos el sitio queda en `https://<tu-usuario>.github.io/<repositorio>/`.

El archivo `.nojekyll` evita que GitHub Pages procese la carpeta con Jekyll.
