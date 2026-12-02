# Proteus → Láser — Conversor Gerber a RDWorks (PNG, SVG, DXF y PLT)

**De Gerber a láser: convierte archivos Gerber de Proteus ARES, KiCad o EasyEDA en el negativo del cobre, las perforaciones y la máscara de pads en dona de una PCB casera, listos para RDWorks (láser CO₂ / Ruida).**

Herramienta web gratuita que convierte archivos **Gerber RS-274X** y taladros **Excellon** en **PNG, SVG, DXF y PLT (HPGL)** para fabricar placas de circuito impreso (PCB) con cortadora o grabadora láser mediante el método del *sticker + cloruro férrico + pintura aislante resistente al calor*. Funciona **100 % en el navegador**: no hay que instalar nada y tus archivos nunca salen de tu equipo.

* **Probar en español:** https://thecrisxd.github.io/Gerber-to-RDworks/
* **Try in English (Gerber to RDWorks / PNG / SVG / DXF converter for PCB laser engraving):** https://thecrisxd.github.io/Gerber-to-RDworks/en/

> **English summary:** Free browser-based **Gerber to RDWorks** converter for **DIY PCB laser engraving** (CO₂ / Ruida lasers). Converts **Proteus ARES, KiCad, and EasyEDA** RS-274X Gerber + Excellon drill ZIPs into real-scale **PNG, SVG, DXF, and PLT (HPGL)** files: copper negative (`Scan`), drill hole outlines (`Cut`), donut-shaped solder pad mask (`Scan`), and a colour-layered multilayer SVG for RDWorks. Runs locally via WebAssembly — your files never leave your computer.

---

## Tabla de contenidos

1. [Qué hace](#qué-hace)
2. [Cómo funciona](#cómo-funciona)
3. [Para qué se hizo: el problema real del taller](#para-qué-se-hizo-el-problema-real-del-taller)
4. [Uso](#uso)
5. [Exportar los archivos desde Proteus ARES](#exportar-los-archivos-desde-proteus-ares)
6. [Archivos que genera](#archivos-que-genera)
7. [Capas y colores en RDWorks (SVG multicapa)](#capas-y-colores-en-rdworks-svg-multicapa)
8. [Flujo completo en la máquina](#flujo-completo-en-la-máquina)
9. [Opciones](#opciones)
10. [Pruebas realizadas y límites conocidos](#pruebas-realizadas-y-límites-conocidos)
11. [Seguridad](#seguridad)
12. [Estructura del repositorio](#estructura-del-repositorio)
13. [Publicar tu propia copia con GitHub Pages](#publicar-tu-propia-copia-con-github-pages)
14. [Licencia y autoría](#licencia-y-autoría)

---

## Qué hace

Recibe el **ZIP de Gerber de Proteus ARES** (o cada archivo por separado) y entrega hasta tres trabajos que comparten exactamente el mismo origen, la misma orientación y el mismo tamaño, además de un **SVG multicapa** listo para separar trabajos por color en RDWorks:

| Trabajo | Qué contiene | Para qué modo del láser |
|---|---|---|
| **1. Negativo del cobre** | Un rectángulo que cubre la placa con «huecos» donde van las pistas y los pads. Las perforaciones quedan como círculos expuestos dentro de cada pad. | **Scan** (Negro): el láser retira el sticker solo donde *no* debe quedar cobre. |
| **2. Perforaciones** | Los contornos de los agujeros (círculos reales en rojo). | **Cut** (Rojo): se cortan los agujeros después del ácido, cuando ya no hay cobre encima. |
| **3. Máscara de pads (donas)** | Anillos en forma de dona alrededor de todos los pads, con el **grosor exacto del pad** (pad menos taladro real; los pads SMD sin agujero salen completos) más un marco azul de referencia. | **Scan** (Verde): después de perforar y pintar la placa con pintura aislante resistente al calor, el láser destapa solo los pads para poder soldar mientras el resto de la placa queda protegida. |

Cada trabajo se entrega en varios formatos (PNG, DXF, PLT, SVG) y todo en **milímetros, con origen en 0,0**. La página además muestra vistas previas separadas (incluyendo las donas verdes sobre las pistas protegidas) y el **tamaño real** del trabajo para comprobarlo en el software del láser.

## Cómo funciona

```mermaid
flowchart LR
  A["ZIP de Proteus ARES<br/>Gerber RS-274X + Excellon"] --> B["Lectura de<br/>Gerber y Excellon"]
  B --> C["Trazos, regiones y pads<br/>(flashes D03 separados)"]
  C --> D["Unión de todo<br/>el cobre en una forma"]
  D --> E["Perforaciones restadas<br/>(círculos expuestos)"]
  E --> F["Espejo, margen y<br/>compensación del haz"]
  F --> G["Rectángulo − cobre<br/>= negativo"]
  G --> H["Trabajo 1<br/>PNG · DXF · PLT · SVG"]
  F --> I["Trabajo 2<br/>círculos de corte<br/>DXF · SVG · PLT"]
  C --> J["Pads D03 − taladros reales<br/>(mismo espejo y origen)"]
  J --> K["Trabajo 3: Donas pads<br/>SVG · PNG · DXF · PLT"]
  H --> L["SVG multicapa RDWorks<br/>Negro · Rojo · Verde · Azul"]
  I --> L
  K --> L
```

1. **Lectura.** Un intérprete propio de Gerber RS-274X (aperturas circulares, rectangulares, ovales, poligonales y macros; trazos con arcos; regiones; repeticiones `SR`; polaridad clara/oscura) y de Excellon. Durante la lectura registra por separado los *flashes* `D03` (los pads) para construir la máscara de pintura sin incluir pistas ni planos de masa. El formato del archivo de taladros (unidades, ceros, dígitos) se **detecta solo**, comparando las posiciones con el cobre.
2. **Geometría.** Cada pista (un trazo con grosor) y cada pad se convierte en un polígono real con [Shapely](https://shapely.readthedocs.io/); todo se une en una sola forma de cobre y se resta de un rectángulo con margen. Es justo la operación que un editor vectorial no logra cuando hay cientos de trazos.
3. **Ajustes.** Espejo horizontal, margen, compensación del haz y limpieza (se cierran rendijas numéricas, se descartan motas, se simplifican vértices sin afectar la precisión).
4. **Perforaciones.** Los taladros del Excellon se restan del cobre: cada uno queda como un círculo expuesto dentro de su pad. La herramienta verifica que todos aparezcan en el resultado.
5. **Máscara de pads (donas).** A partir de los pads detectados (`D03`) —conservando sus medidas exactas y esquinas vivas en pads cuadrados— se resta el diámetro real de cada perforación o ranura del Excellon. Luego se aplican el mismo espejo horizontal y el mismo desplazamiento `(dx, dy)` del Trabajo 1 y se añade un marco azul del tamaño exacto `W × H` para impedir que RDWorks recorte márgenes y desalinee el origen.
6. **Salidas.** PNG a escala real (Pillow), DXF R12, PLT (HPGL), SVG individuales por trabajo y un **SVG multicapa combinado** separado por grupos y colores para RDWorks. En la web también se genera un ZIP con todo.

**Versión web.** El mismo programa de Python corre dentro del navegador gracias a [Pyodide](https://pyodide.org/) (Python compilado a WebAssembly), dentro de un *Web Worker* para que la página no se congele. No hay servidor: GitHub Pages solo entrega los archivos.

**Tecnologías:** Python · Shapely · Pillow · NumPy · Pyodide / WebAssembly · HTML + JavaScript · GitHub Pages.

## Para qué se hizo: el problema real del taller

El método de fabricación que resuelve es este:

1. Se pega un **sticker** sobre la placa de cobre.
2. El **láser CO₂ (modo Scan)** retira el sticker solo en las zonas donde *no* debe quedar cobre.
3. El **cloruro férrico** ataca el cobre expuesto; las pistas y los pads, protegidos por el sticker, se conservan.
4. Se limpia la placa y se **perforan los agujeros** (con el láser en modo Cut si el sustrato lo permite, o con broca guiándose por los centros ya comidos por el ácido).
5. Se aplica una capa uniforme de **pintura aislante resistente al calor** (no diluible en alcohol isopropílico, pensada para proteger pistas de la oxidación y soportar la temperatura del cautín).
6. Con la placa de nuevo en la misma posición, el **láser (modo Scan, capa verde)** retira la pintura únicamente sobre las **donas exactas de los pads**, dejándolos descubiertos y listos para soldar mientras el resto de la placa permanece cubierto y aislado.
7. Se montan los componentes y se sueldan.

Para que eso funcione hacían falta varias cosas que ninguna herramienta resolvía junta. Cada decisión de diseño responde a un problema concreto:

| Problema que apareció | Qué hace la herramienta |
|---|---|
| Al abrir el PDF/SVG de ARES en un editor vectorial, convertir los trazos a trayectos y unirlos **se bloqueaba con cientos de trayectos** (más de 689 en la placa de prueba). | Hace la conversión y la unión con geometría computacional, en segundos, sin importar cuántos trazos haya. |
| RDWorks recibía **líneas con grosor** y las mostraba como trayectos (las «flechas rojas») en vez de un dibujo de la placa; en modo Scan solo se rellenan áreas. | Entrega una **imagen en blanco y negro a escala real** (y polígonos cerrados en SVG/DXF): cada trazo y pad ocupa su superficie real conservando las proporciones. |
| El láser debe quitar el sticker **donde no hay cobre**, no donde sí. | Genera el **negativo**: lo que se graba es el fondo; pistas y pads quedan protegidos. También permite elegir el modo contrario (positivo). |
| El láser trabaja sobre la cara de cobre, vista desde abajo. | **Espejo horizontal** automático para el cobre inferior (se puede forzar o desactivar). |
| En el Gerber de cobre los pads son sólidos; el agujero solo existe en el archivo de taladros, así que **las perforaciones desaparecían**. | Lee el Excellon y deja cada perforación como un **círculo expuesto** dentro del pad: el ácido retira ese punto de cobre y queda la guía para perforar o cortar. |
| Cortar los agujeros con el mismo archivo de Scan no sirve: el corte necesita **líneas**, no relleno. | Un **segundo trabajo** con los contornos de los círculos (rojos, modo Cut) en el mismo origen y tamaño, para reposicionar la placa y cortar. |
| El haz del láser tiene ancho: el agujero cortado sale más grande que el dibujado y el corte puede rozar el borde del cobre. | **Kerf** (el círculo de corte se achica para que el agujero salga exacto) y **holgura** (el círculo expuesto queda algo más grande que el corte, dejando material limpio alrededor). |
| Al pintar la placa con pintura aislante térmica, **había que destapar únicamente los pads** sin tocar las pistas vecinas ni volver a pasar el láser por los agujeros ya hechos. | Extrae solo los pads (`D03`), resta el taladro real y genera un **tercer trabajo en forma de dona** con el grosor exacto del pad (más ajuste opcional `--ajuste-mascara`). |
| Al importar en RDWorks un SVG que solo tiene pads internos, el programa recorta el lienzo al primer pad y **se pierde la alineación** respecto al Trabajo 1. | Incluye un **marco de referencia azul (`Output: No`)** del tamaño exacto `W × H` y ofrece un **SVG multicapa** donde todas las capas comparten origen y se activan/desactivan por color. |
| Al ampliar el PNG, los bordes se veían **pixelados**. | Suavizado por supermuestreo (4×4) que **no cambia el tamaño en píxeles ni la escala** (y se puede desactivar para obtener 1 bit puro). |
| Proteus incluye el contorno de la placa dentro del Gerber de cobre y salía como un marco protegido alrededor de todo. | Lo detecta, lo **quita del cobre** y lo usa solo para dimensionar el rectángulo. |
| Había un flujo que funcionaba con KiCad (Gerber → conversor web → SVG → RDWorks), pero no con Proteus. | El Gerber de ARES alimenta el mismo flujo **sin pasar por KiCad**. |
| Convertir archivos obligaba a estar frente a un equipo con todo instalado. | Es una **página gratuita** que funciona desde cualquier lugar y dispositivo, sin instalar nada y sin subir los archivos a ningún servidor. |

## Uso

### Versión web (recomendada)

1. Abre la página.
2. **Sube los archivos:** el ZIP de ARES completo, o por separado el Gerber de cobre, los taladros (Drill) y, opcionalmente, el contorno de placa.
3. **Elige qué quieres obtener:**
   - *¿Qué debe grabar el láser?* — **El fondo (negativo)** o **El cobre (positivo)**.
   - *Espejo horizontal* — **Automático**, **Sí** o **No**.
   - *¿Qué archivos necesitas?* — **Trabajo completo para Scan**, **Solo las perforaciones**, **Negativo + Perforaciones** o **Solo máscara de pads (donas para Scan)**.
   - *Máscara de pads (pintura aislante resistente al calor)* — marca **Incluir Trabajo 3: donas alrededor de todos los pads (Scan)** y/o **Generar también un único SVG multicapa para RDWorks** (ambas activas por defecto).
4. Pulsa **Convertir**, revisa las vistas previas (Trabajo 1, Trabajo 2 y Trabajo 3 con las donas verdes sobre las pistas) y la medida real, y **descarga** los archivos (uno por uno o todo en un ZIP).

Las opciones avanzadas (margen, compensación del haz, ajuste de máscara de pads, resolución, kerf, holgura, formatos…) se recuerdan automáticamente en el navegador.

> La primera visita descarga el motor (unos 15–20 MB); después queda en la caché del navegador. Requiere un navegador actual con *Web Workers* de módulo (Chrome, Edge, Firefox o Safari recientes).

### Consola (`ares_a_laser.py`)

```bash
pip install shapely pillow                # basta para leer el ZIP de Gerber de ARES
pip install ezdxf pymupdf svgelements     # solo si además quieres leer DXF, PDF o SVG

python ares_a_laser.py "Proyecto - CADCAM.zip"
python ares_a_laser.py "Proyecto - CADCAM.zip" --mascara-pads --svg-multicapa
python ares_a_laser.py "Proyecto - CADCAM.zip" --perforaciones --kerf 0.1 --holgura-agujero 0.1 --mascara-pads --svg-multicapa
python ares_a_laser.py "Proyecto - CADCAM.zip" --solo-mascara-pads --ajuste-mascara 0.05
python ares_a_laser.py                    # modo asistente: te va preguntando
python ares_a_laser.py <archivo> --listar # solo diagnóstico, no escribe nada
```

Los resultados se guardan junto al archivo de entrada. En modo interactivo, si detecta taladros o pads y no indicaste opciones, el programa te pregunta si quieres incluir las perforaciones y la máscara de pads en forma de dona.

## Exportar los archivos desde Proteus ARES

En ARES: **Output → Generate Gerber/Excellon Files**.

- Formato **RS274X**.
- Marca **Bottom Copper** y **Drill** (y opcionalmente **Board Edge**).
- **Desmarca** «Edge (will appear on all layers)» (si queda marcada, la herramienta igual detecta y quita el marco, pero conviene evitarlo).
- Deja la reflexión en **Normal**: la herramienta espeja sola. Si ya espejaste en ARES, elige «No espejar».

ARES entrega un ZIP con archivos `.TXT` / `.GBR` y `.DRL`.

## Archivos que genera

| Trabajo | Archivo | Descripción |
|---|---|---|
| **1** | `*_negativo.png` | Imagen en blanco y negro a escala real (1000 ppp por defecto, bordes suavizados). **Negro = lo que graba el láser**, blanco = lo que se queda. Es la vía más segura para RDWorks en modo Scan. |
| **1** | `*_negativo.dxf` | Vectorial (DXF R12, mm, origen en 0,0). |
| **1** | `*_negativo.plt` / `.svg` | Respaldos en HPGL y SVG (capa negra `TRABAJO1_COBRE_SCAN`). |
| **2** | `*_perforaciones.dxf` | Círculos verdaderos (entidades `CIRCLE`) en **rojo**, para modo Cut. |
| **2** | `*_perforaciones.svg` | Contornos **rojos sin relleno** (`TRABAJO2_PERFORACIONES_CUT`), para modo Cut. |
| **2** | `*_perforaciones.plt` | Contornos en HPGL. |
| **2** | `*_perforaciones.png` | *(Opcional)* círculos negros rellenos, para modo Scan. |
| **3** | `*_mascara_pads.svg` | Donas de pads en **verde** (`TRABAJO3_MASCARA_PADS_SCAN`, modo Scan) + marco **azul** de referencia (`W × H`, `Output: No`) para mantener el origen exacto en RDWorks. |
| **3** | `*_mascara_pads.png` | Donas negras sobre fondo blanco a escala real (modo Scan). |
| **3** | `*_mascara_pads.dxf` | Donas vectoriales en **verde** (capa `MASCARA_PADS`, ACI 3, modo Scan). |
| **3** | `*_mascara_pads.plt` | Donas en HPGL. |
| **1+2+3** | `*_capas_rdworks.svg` | **SVG multicapa único** con todos los trabajos activos alineados y separados por color/grupo para abrir directamente en RDWorks. |
| — | `*_resultado.zip` | Todos los archivos juntos (versión web). |

## Capas y colores en RDWorks (SVG multicapa)

Tanto el archivo combinado `*_capas_rdworks.svg` como el archivo individual `*_mascara_pads.svg` asignan colores explícitos a cada elemento para que RDWorks cree las capas automáticamente al importar:

| Color en SVG | ID de capa (`<g>`) | Modo en RDWorks | Cuándo activar `Output: Yes` |
|---|---|---|---|
| **Negro (`#000000`)** | `TRABAJO1_COBRE_SCAN` | **Scan** | **Etapa 1:** retirar el sticker antes del baño de ácido. |
| **Rojo (`#ff0000`)** | `TRABAJO2_PERFORACIONES_CUT` | **Cut** | **Etapa 2 (opcional):** cortar perforaciones con el láser tras el ácido (si no perforas con broca). |
| **Verde (`#008000`)** | `TRABAJO3_MASCARA_PADS_SCAN` | **Scan** | **Etapa 3:** retirar la pintura aislante térmica solo en las donas de los pads. |
| **Azul (`#0000ff`)** | `MARCO_REFERENCIA_NO_GRABAR` | **Output: No** | Nunca grabar; mantiene intacto el rectángulo `W × H` y sirve para verificar el encuadre (*Frame*) en la máquina. |

## Flujo completo en la máquina

1. **ARES** → exportar Gerber/Excellon (ver arriba).
2. **Esta herramienta** → subir el ZIP, elegir *negativo*, *espejo automático*, los trabajos que necesites y dejar activas las opciones de **Máscara de pads** y **SVG multicapa** → **Convertir**. Anota el **tamaño real** que muestra.
3. **Fija un tope o escuadra física** en la cama del láser para poder retirar la placa y volver a apoyarla en la misma posición exacta entre etapas.
4. **RDWorks — Etapa 1 (cobre):** importa `*_negativo.png` (o `*_capas_rdworks.svg` dejando solo la capa **Negra** en `Output: Yes`), comprueba la medida exacta `W × H`, asigna **Scan** (1000 ppp ≈ 0,025 mm de intervalo; desactiva o calibra el escaneo bidireccional). Haz una **prueba en un recorte** y luego graba el sticker de la placa. Limpia con alcohol isopropílico.
5. **Cloruro férrico:** ataca solo el cobre expuesto, incluidos los círculos centrales de cada pad.
6. **Limpieza y perforado — Etapa 2:** retira el sticker restante, limpia la placa y perfora los agujeros con broca (usando los círculos comidos por el ácido como guía) o con RDWorks usando la capa **Roja** (`*_perforaciones.dxf` / `*_capas_rdworks.svg`, modo **Cut**) si el sustrato es apto para corte láser.
7. **Pintura aislante térmica:** aplica una capa fina y uniforme de pintura resistente al calor (no soluble en alcohol isopropílico) sobre la cara del cobre y déjala secar/curar por completo.
8. **RDWorks — Etapa 3 (destapar pads):** apoya la placa en la misma escuadra física, usa `*_mascara_pads.svg` (o `*_capas_rdworks.svg`) dejando únicamente la capa **Verde** en `Output: Yes` (modo **Scan**) y la capa **Azul** en `Output: No`. Haz una prueba de potencia en un recorte pintado para evaporar solo la pintura sin recalentar el cobre, y ejecuta el grabado: las donas quedarán limpias de pintura para soldar y las pistas permanecerán aisladas.
9. Limpia residuos de ceniza con alcohol isopropílico (que no diluye la pintura curada), monta los componentes y suelda.

## Opciones

| En la web | En la consola | Qué hace |
|---|---|---|
| ¿Qué debe grabar el láser? | *(negativo por defecto)* · `--positivo` | Negativo (el fondo) o positivo (el cobre). |
| Espejo horizontal | *(automático)* · `--espejo` · `--sin-espejo` | Espeja el cobre inferior; se puede forzar. |
| ¿Qué archivos necesitas? | *(trabajo 1)* · `--perforaciones` · `--solo-perforaciones` · `--solo-mascara-pads` | Elige trabajo 1, trabajo 2, ambos o solo la máscara de pads. |
| Incluir Trabajo 3: donas de pads | `--mascara-pads` · `--sin-mascara-pads` | Genera la capa en forma de dona alrededor de cada pad (pad menos taladro real). |
| SVG multicapa para RDWorks | `--svg-multicapa` | Une todas las capas activas en un único `*_capas_rdworks.svg` separado por colores. |
| Ajuste máscara de pads | `--ajuste-mascara MM` | Ajusta el contorno exterior de las donas en mm (`0` = grosor exacto del pad; positivo ensancha, negativo achica). |
| Margen | `--margen MM` | Margen alrededor del diseño (2 mm; 0,5 mm si hay contorno de placa). |
| Compensación del haz | `--compensacion MM` | Ensancha el cobre para que las pistas no salgan más delgadas. |
| Resolución | `--dpi N` | Resolución del PNG (la escala real no cambia). |
| Suavizar bordes | `--sin-suavizado` | Desactiva el suavizado (PNG de 1 bit puro, útil si RDWorks aplica tramado en bordes grises). |
| Kerf del láser | `--kerf MM` | Achica el círculo de corte para que el agujero salga exacto. |
| Holgura del círculo expuesto | `--holgura-agujero MM` | Hace el círculo expuesto algo más grande que el corte. |
| Forzar diámetro expuesto | `--diam-agujero MM` | Usa un diámetro fijo en vez del del taladro. |
| Dejar expuestas las perforaciones | `--sin-agujeros` | Desactiva los círculos expuestos. |
| PNG relleno de perforaciones | `--png-perforaciones` | Agrega el PNG de círculos rellenos (Scan). |
| Formatos de salida | `--formatos png dxf plt svg` | Elige qué archivos generar. |
| — | `--listar` | Diagnóstico: lista archivos, taladros y medidas sin escribir nada. |
| — | `-o RUTA` | Carpeta o prefijo de salida. |

## Pruebas realizadas y límites conocidos

**Qué se verificó**

- El intérprete de Gerber se comparó, píxel a píxel, con una implementación independiente ([`gerbonara`](https://pypi.org/project/gerbonara/)) sobre placas sintéticas (pads redondos, cuadrados, ovales y poligonales, macros, arcos, regiones y polaridad clara): sin diferencias reales. `gerbonara` se usó solo para validar; **no es una dependencia**.
- Siete variantes de formato de Excellon (milímetros/pulgadas, distintas supresiones de ceros, con y sin cabecera) se detectan correctamente.
- Con un **Gerber real de Proteus 8.16** (placa de unos 125 × 69 mm): 62 de 62 taladros caen sobre cobre y los círculos de corte coinciden con los círculos expuestos con una desviación máxima de 0,002 mm.
- La máscara de pads (Trabajo 3) se probó sobre pads circulares, cuadrados, ovalados y SMD, verificando que las donas conserven el diámetro exterior exacto del pad, resten el diámetro real del taladro y compartan origen y dimensiones `W × H` con los Trabajos 1 y 2.
- Los DXF, PLT y SVG (individuales y multicapa) generados se validaron con relleno par-impar y coinciden con el PNG.
- La página se probó en un navegador real (subida de archivos, menús, conversión, vistas previas y descargas) con los mismos resultados que la versión de consola.

**Límites**

- Validado con un proyecto real de Proteus 8.16 y placas sintéticas; faltan más proyectos y otros programas de diseño (cualquier Gerber RS-274X estándar debería funcionar, sin garantía).
- La **máscara de pads (Trabajo 3)** depende de los *flashes* `D03` del Gerber de cobre (estándar en Proteus ARES y KiCad); no está disponible para entradas PDF/SVG/DXF ni en Gerbers donde los pads vengan dibujados como regiones en vez de *flashes*.
- Pensado para **placas de una cara** (se usa una capa de cobre a la vez).
- La compatibilidad del DXF R12 y del SVG multicapa varía según la versión de RDWorks: revisa siempre que cada color aparezca en su capa y que el tamaño total coincida con el indicado; el **PNG de 1 bit** sigue siendo el respaldo más seguro para Scan.
- La primera visita necesita internet para descargar el motor.
- La versión web lee Gerber y Excellon; PDF, SVG y DXF de entrada solo están en la consola.
- El espejo automático se decide por el nombre del archivo (cobre inferior → sí); si hay dudas, fuérzalo y comprueba con una prueba en recorte.
- **Comprueba siempre el tamaño y la orientación** en tu software láser antes de grabar la placa definitiva.

## Seguridad

- **Cortar fibra de vidrio (FR4) o baquelita con un láser CO₂ libera humos tóxicos** y carboniza la resina (dejando bordes conductores). Usa extracción potente y prueba en un recorte; para FR4 es preferible taladrar con broca usando los círculos expuestos como guía.
- **No uses sticker de PVC**: al quemarse libera cloro y ácido clorhídrico, que dañan la máquina y son tóxicos.
- **Pinturas aislantes de alta temperatura:** al remover pintura con láser se liberan vapores de solventes o resinas; deja curar bien la pintura antes de grabar, trabaja siempre con extracción activa y calibra la potencia mínima necesaria para limpiar el cobre sin quemar el sustrato.
- El cobre refleja el haz del CO₂: empieza con potencia baja en las pruebas.

## Estructura del repositorio

```text
.
├── index.html                               # Aplicación web en español (incluye el motor Python)
├── en/index.html                            # Versión completa en inglés (generada con tools/build_en.py)
├── Online ares_a_RDworks.py                 # La misma lógica como programa de consola
├── tools/
│   ├── en_template.html                     # Plantilla HTML/SEO en inglés
│   └── build_en.py                          # Sincroniza en/index.html desde index.html
├── sitemap.xml                              # Mapa del sitio bilingüe (ES / EN) para Google y Bing
├── og-image.png / og-image-en.png           # Miniaturas Open Graph (1200×630) al compartir el enlace
├── 31a4863a29540115c1cee47b63293265.txt     # Clave pública de verificación para IndexNow (Bing / Edge)
├── .github/workflows/indexnow.yml           # Notificación automática a IndexNow tras publicar en Pages
└── README.md
```

`index.html` contiene el motor Python integrado. Cada vez que modifiques `index.html`, ejecuta `python3 tools/build_en.py` para regenerar `en/index.html` automáticamente sin duplicar cambios a mano.

## Publicar tu propia copia con GitHub Pages

1. Crea un repositorio público y sube `index.html` (con ese nombre exacto) en la raíz.
2. Ve a **Settings → Pages**, elige **Deploy from a branch**, rama `main`, carpeta `/ (root)` y **Save**.
3. En cerca de un minuto aparece la dirección: `https://TU-USUARIO.github.io/NOMBRE-DEL-REPOSITORIO/`.

## Licencia y autoría

- **Licencia:** por definir.
- **Autor:** TheCrisXD.
