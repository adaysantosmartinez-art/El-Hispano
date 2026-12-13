# EL HISPANO — periódico digital automático

Periódico de una sola página (portada de España, internacional, política, economía, mercados, deportes, buenas noticias y «Tal día como hoy»), generado con Python y publicado en **GitHub Pages**. Se actualiza solo cada hora con **GitHub Actions** y se puede **instalar como aplicación (PWA)**.

Solo usa la biblioteca estándar de Python 3.8+: **no hay que instalar nada** (ni dependencias, ni claves de API, ni coste).

## Estructura

| Ruta | Qué es |
|---|---|
| `generar.py` | Programa principal (doble clic o `python generar.py`). |
| `hispano/config.py` | **Todos los ajustes**: medios (RSS) de cada sección, índices bursátiles, límites. |
| `hispano/noticias.py` | Descarga RSS/Atom, elimina duplicados entre medios, ordena por relevancia. |
| `hispano/mercados.py` | Datos bursátiles reales (Yahoo Finance, respaldo Stooq). |
| `hispano/historia.py` | «Tal día como hoy» (fichas propias + Wikipedia). |
| `hispano/render.py` | Construye el HTML. |
| `app/` | Archivos de la web: `estilo.css`, `hispano.js`, `manifest.webmanifest`, `service-worker.js`, `icons/`, `img/`. |
| `datos/efemerides.json` | Fichas históricas revisadas a mano (46 fichas, 43 fechas). |
| `site/` | **Carpeta lista para publicar** en GitHub Pages (la regenera `generar.py`). |
| `.github/workflows/publicar.yml` | Actualización y publicación automáticas. |
| `tests/` | 20 pruebas automáticas (funcionan sin Internet). |
| `scripts/crear_iconos.py` | Regenera iconos a partir del logo (necesita `pip install pillow`; solo si cambias el logo). |
| `legacy/` | Archivos del proyecto original, conservados (ver abajo). |

## Publicar en GitHub, paso a paso

1. Sube **todo el contenido de esta carpeta** a tu repositorio (el actual `NewsSpain` sirve), **manteniendo la carpeta oculta `.github`**.
2. Ve a **Settings → Pages → Build and deployment → Source** y elige **GitHub Actions**.
3. Ve a **Actions → «Actualizar y publicar EL HISPANO» → Run workflow**.
4. Cuando termine en verde, tu web estará en `https://TU-USUARIO.github.io/NOMBRE-DEL-REPOSITORIO/` (aparece también en Settings → Pages).
5. Desde entonces se regenera sola cada hora, y cada vez que subas cambios al código.

Si quieres borrar el flujo antiguo («Actualizar y publicar NewsSpain»), basta con sustituir `.github/workflows/publicar.yml` por el nuevo (mismo nombre de archivo).

### Cómo funciona la actualización
- Cron `7 * * * *` (cada hora al minuto 7): evita la congestión de la hora en punto; antes era cada 30 minutos (48 ejecuciones/día, innecesarias para un periódico). Para cambiarlo, edita esa línea.
- `concurrency` impide dos publicaciones simultáneas.
- Primero se ejecutan las pruebas; después se genera `site/`. **Si no se descarga ninguna noticia, el flujo falla y no publica**: la web conserva la última edición buena. Si solo fallan algunas fuentes, se publica con las demás.
- La fecha de «Tal día como hoy» se calcula en **hora de Madrid** (no en UTC), así que cambia a medianoche española.
- Aviso de GitHub: en repositorios públicos, las tareas programadas se desactivan tras 60 días sin actividad; basta con pulsar «Run workflow» o hacer un cambio para reactivarlas.

## Usarlo en tu ordenador
Doble clic en `generar.py` (o `python generar.py`): descarga, genera `site/index.html` y lo abre en el navegador. Opciones: `--no-abrir`, `--comprobar` (qué fuentes responden), `--sin-red`, `--fecha AAAA-MM-DD` (probar «Tal día como hoy»). Para ejecutar las pruebas: `python -m unittest discover -s tests -t .`

## Instalar como aplicación (PWA)
Es una **aplicación web progresiva**: se instala desde el navegador, no desde tiendas. **No es una app nativa** de Google Play ni de la App Store.
- **Android (Chrome):** menú ⋮ → «Instalar aplicación».
- **iPhone/iPad (Safari):** Compartir → «Añadir a pantalla de inicio».
- **Windows (Chrome/Edge):** icono de instalar en la barra de direcciones, o ⋮ → «Instalar EL HISPANO».
- **Mac:** Chrome/Edge igual que en Windows; Safari (Sonoma o posterior): Archivo → «Añadir al Dock».

Los iconos (192, 512, maskable 512, Apple Touch 180, favicon) se hicieron con tu logo **sin redibujarlo**: solo se recortó el margen blanco, se escaló proporcionalmente y se centró sobre fondo blanco. Sin conexión, la app muestra la última edición guardada (las noticias no se actualizan sin Internet).

## Qué hace cada sección y sus límites (léelo)

**Noticias.** Titulares y extractos de los RSS de los medios, con enlace al original, autor (si el feed lo da) y hora de Madrid. La relevancia combina: lugar que cada medio da a la noticia en su portada, cuántos medios la cuentan y, en menor medida, la hora. Las noticias repetidas entre medios se fusionan («También lo cuentan: …»). La opinión va en un bloque aparte dentro de Política.
- Los **resúmenes son los extractos que publica cada medio** (recortados). No se reescriben «con palabras propias» porque eso requeriría un modelo de lenguaje/API de pago; no lo he simulado.
- **Imágenes:** se enlazan las miniaturas del propio RSS (no se descargan ni guardan), con crédito al medio. Es práctica habitual de los agregadores, pero depende de las condiciones de cada medio. Para quitarlas: `MOSTRAR_IMAGENES_NOTICIAS = False` en `hispano/config.py`.
- **Fuentes nuevas sin verificar:** no tenía acceso a Internet desde mi entorno de desarrollo, así que no he podido comprobar en vivo las direcciones RSS (varias son las originales de tu proyecto; otras, como Marca, AS, regionales o Expansión, son las que conozco pero pueden haber cambiado). Tras la primera ejecución mira el registro de Actions o ejecuta `python generar.py --comprobar`: las que fallen aparecen como `[--]` y se saltan sin romper nada; corrígelas o bórralas en `config.py`.
- Las **buenas noticias** se filtran por palabras clave en feeds de ciencia/medio ambiente y se complementan con medios de periodismo constructivo. Es una selección automática: no puedo verificar cada historia, por eso cada una enlaza a su fuente.

**Mercados.** Datos reales de **Yahoo Finance** (API de gráficos gratuita, sin clave, **no oficial**: Yahoo no garantiza su disponibilidad y a veces bloquea IPs de servidores en la nube). Respaldo: Stooq (solo cierres diarios; puede exigir clave). Retraso habitual de 15 min o más, indicado en la web. Si ninguna fuente responde, el índice no aparece y la web lo dice; **nunca se muestran cifras simuladas**. Intervalos: 1D, 5D, 1M, 6M, 1A. Es información, no asesoramiento. Alternativa si Yahoo falla: una API con clave gratuita (Twelve Data, Alpha Vantage), con límites de peticiones diarias bajos.

**Tal día como hoy.**
- **Fichas propias** (`datos/efemerides.json`): 46 fichas con fecha, título, lugar, contexto, relato, importancia y fuente, para **43 fechas del año**; las fechas anteriores a 1582 se citan en calendario juliano. Escribirlas a mano para los 366 días con la calidad pedida es un trabajo grande; puedes ampliarlas añadiendo objetos al JSON con el mismo formato.
- **Wikipedia en español** (API oficial de efemérides, gratuita, texto CC BY-SA con cita) completa cada bloque hasta 3 entradas. Cubre los 366 días **cuando hay conexión**, pero esas entradas solo traen título, frase del día y relato (sin «contexto» ni «importancia», que no se inventan). Las imágenes solo se muestran si están en Wikimedia Commons con licencia libre (se comprueba).
- Sin Internet, o si Wikipedia falla, se muestran solo las fichas propias; los días sin ficha propia lo indican con un aviso honesto. **No he podido probar la API de Wikipedia en vivo** (solo con respuestas simuladas): comprueba el primer día que corra en Actions.

## Qué he conservado y qué he movido (`legacy/`)
Nada se ha borrado; lo antiguo está en `legacy/`:
- `generar.py` (original) y `NewsSpain_App_Instalable/`: **hallazgo importante**: el flujo antiguo ejecutaba el `generar.py` de la raíz, que **no** incluía el enlace al manifest ni el service worker (solo la copia de `NewsSpain_App_Instalable` los tenía), por lo que la PWA publicada no era instalable. Ahora todo está unificado.
- `workflows/publicar.yml` (copia duplicada sin PWA), `github_workflows/publicar.yml` (el flujo vigente anterior), `periodico.html` (salida antigua), `README.md` y `Newspain.zip` (un acceso directo `.lnk` de Windows).
Se mantiene el sistema de generación automática, GitHub Actions y GitHub Pages; el nombre del repositorio puede seguir siendo `NewsSpain`.

## Servicios externos
| Servicio | Para qué | Coste | Límites |
|---|---|---|---|
| RSS de los medios | Noticias | Gratis | Pueden cambiar o bloquear; uso según sus condiciones |
| Yahoo Finance (no oficial) / Stooq | Bolsa | Gratis | Sin garantía; retraso; posibles bloqueos |
| Wikipedia / Wikimedia Commons | Historia e imágenes libres | Gratis | CC BY-SA; hay que citar |
| GitHub Actions / Pages | Ejecutar y alojar | Gratis en repos públicos (con cuotas) | Tareas programadas pausadas tras 60 días sin actividad |
