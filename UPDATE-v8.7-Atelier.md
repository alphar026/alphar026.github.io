# An Unfinished Cartography · v8.7 Atelier (local first)

Actualización **overlay** para 8.6.2: descomprimir y copiar las carpetas y archivos
sobre el repositorio existente. No reemplazar el repositorio entero ni borrar archivos.
No incluye ninguna entrada, fotografía personal, colección, ni assets/atlas; preserva
las entradas de Pages CMS, el atlas, los workflows, la navegación Return to atlas,
el diseño de portada y la configuración existentes. Los cambios públicos están
limitados a Photography, Poetry, el layout de entrada Poetry y los filtros de Music.

## Instalación (Windows)
1. En GitHub Desktop: seleccionar alphar026.github.io, Fetch origin y Pull origin si aparece.
   Revisa que tus cambios actuales estén respaldados en commits. Si hay cambios locales,
   no los descartes.
2. Repository > Show in Explorer. Extrae el ZIP en otra carpeta y copia su contenido
   sobre la raíz del repositorio (donde está _config.yml). Acepta sustituir únicamente
   los archivos incluidos. No borres otros archivos.
3. GitHub Desktop: revisar Changes, escribir "Atelier v8.7" y Commit to main y Push origin.
4. En Explorer abrir _atelier y hacer doble clic en Start Atelier.cmd. Requiere Python
   3.10+ instalado en Windows. En el primer inicio, instala dependencias desde PyPI
   si faltan (Python, PyYAML, Pillow, pillow-heif), así que necesita Internet esa vez.
   Si Python no está instalado, instalarlo previamente desde python.org con Add Python to PATH.
   Mantener la ventana abierta mientras se usa Atelier. El navegador abre http://127.0.0.1:8765/.
   Si el puerto está ocupado, cerrar la instancia anterior.
   En macOS el archivo Start Atelier.command es opcional (puede requerir permisos de ejecución).

## Uso
- Selecciona una de las ocho disciplinas. New work o abrir una entrada existente.
- Drop files para subir; Photography permite varias imágenes, cambiar orden por arrastre
  o botones, cinco composiciones y separación. Las imágenes JPEG, PNG, WebP se copian
  tal cual; HEIC/HEIF se convierten a JPEG de calidad 95, resolución original, si el
  decodificador funciona. No se altera el archivo del que partiste. No hay limpieza
  automática de metadatos en los archivos copiados.
- Poetry: título, autor, fuente, texto conservando versos, reflexión, temas, tipografía,
  tamaño, interlineado y alineación. Book recreation usa una imagen fotográfica
  generada reutilizable y texto editable. Esta versión tiene un escenario frontal y sólo
  admite fragmentos breves (no reproduce una edición real). El texto es seleccionable
  en la vista de lectura. Original page photograph usa tu fotografía. No se genera
  un libro nuevo con IA en cada publicación.
- Music: audio, portada, notas, formato y enlace SoundCloud; el reproductor y visualizador
  de audio público preexistentes siguen funcionando. Essays: texto Markdown con botones
  básicos de formato; Research: metodología/resultados, galería y video. Books: autor,
  ISBN, estado, fuente; Learning: tema y cuaderno; Visual Arts: técnica, video y enlace.
  Los seis editores secundarios utilizan los esquemas existentes y son editores iniciales;
  no son todavía sistemas de composición visual libre ni disponen de todos los bloques
  avanzados propuestos. La vista previa de Markdown es textual, no un render Jekyll.
- Save draft conserva texto y referencias de medios fuera del repositorio, en
  %USERPROFILE%\.cartography-atelier\<identificador de la ruta>\ en Windows. Guarda antes
  de cambiar de trabajo. Los borradores no se sincronizan entre equipos. No guardes
  los únicos originales en Atelier; conserva tus propios archivos.
- Publish guarda un borrador, verifica que estés en main y que el árbol de trabajo
  esté limpio, intenta fetch/fast-forward, escribe únicamente esa entrada y los medios
  nuevos, hace commit y push usando Git y sus credenciales existentes. No guarda tokens.
  Si algo falla, se muestra el error. Si el contenido ya se escribió localmente, puedes
  terminar con GitHub Desktop. No usa force push ni borra los archivos originales.
- Prepare for Desktop es la alternativa: escribe el contenido en el repositorio, sin
  commit ni push. Revisar los cambios en GitHub Desktop y publicar como antes.
- Un push confirmado no equivale a deploy confirmado. Revisa Actions en GitHub; el
  workflow atlas.yml existente aún calcula relaciones antes de desplegar y puede tardar.
  No se modificó para no arriesgar el historial. Separar el cálculo del despliegue es
  la siguiente mejora de infraestructura recomendada.
- Pages CMS sigue operativo mientras evaluamos Atelier, pero no editar a la vez una
  misma entrada en los dos sistemas. Pages CMS no conoce los campos atelier_* nuevos;
  evita usarlo para editar las composiciones creadas aquí. No subas borradores al repo público.

## Límites
Local en tu equipo, no panel remoto desde cualquier dispositivo. No base de datos
ni servicio en la nube nuevo. Los archivos de medios están limitados a 45 MB cada
uno (audios/videos grandes conviene alojarlos aparte); GitHub Pages tiene además
sus propios límites de almacenamiento. No todas las extensiones multimedia se
reproducen en todos los navegadores. La interfaz del editor no es un Jekyll completo:
la vista previa es representativa (se comparte la lógica de diseño de fotografía
y poesía), pero la web definitiva conserva el diseño del sitio y su CSS global.
No incorpora OCR, un editor de perspectiva 3D, más escenas realistas, histórico de
borradores, despublicación, gestión avanzada de bloques, edición visual libre, ni
sincronización remota de borradores. El historial publicado sigue en Git.

## Validación
Verificación de sintaxis Python y JS y prueba HTTP integrada con repositorio Git
temporal y remoto local: autenticación, lectura de las 8 colecciones, importación
de imágenes, borrador persistido fuera del repo, publicación y push de galería,
edición conservando metadatos no editados, detección de conflictos, saltos de verso,
recurso fotográfico, protección contra cambios pendientes. No se probó HEIC por
falta de pillow-heif en el entorno de prueba. No se pudo ejecutar Chromium (binario
ausente), Ruby/Jekyll ni el GitHub real del usuario; no se afirma haber verificado
la interfaz visual, la compilación final ni las credenciales de Windows. La prueba
se ejecutó sobre la base guardada v8.5 más parches 8.5/8.6/8.6.1/8.6.2, no contra el
repositorio remoto actual.
