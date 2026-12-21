# Newton Usage — clásico y barra delgada

La misma consulta de límites de Codex CLI de v0.1, con una interfaz horizontal
de 336 × 104 píxeles en modo Clásico o 350 × 28 píxeles en Barra delgada, esquinas redondeadas y sin barra de título. El modo
Siempre visible está activado al iniciar.

## Actualizar desde una versión anterior
1. Cierra el widget anterior.
2. Extrae todos los archivos del ZIP en una carpeta nueva.
3. Si falta Pillow, instala con python -m pip install pillow (Linux: python3 -m pip install pillow en un entorno virtual o instala python3-pil.imagetk). En Windows abre iniciar_windows.bat; en Linux ejecuta:
   sh iniciar_linux.sh
4. Arrastra el widget con el botón izquierdo para moverlo.
5. Clic derecho: Actualizar ahora, Detalles y estado, Siempre visible,
   Diseño (Clásico o Barra delgada), Tamaño (85%, 100% o 125%), Cerrar.
   La máscara se recuerda al reiniciar. Barra delgada comienza arriba al centro;
   arrástrala a un espacio libre de la barra de título. Es una ventana flotante,
   no se integra ni modifica las ventanas de otras aplicaciones.

No necesitas reinstalar Codex si ya lo usas. Si no está en PATH, en Windows se
busca también la ubicación estándar del instalador oficial. El widget consulta
el mismo account/rateLimits/read, no envía instrucciones a un modelo y utiliza
la cuenta de ChatGPT ya autenticada. El historial de v0.1 se conserva en su
misma ubicación.

## Instalación si aún no tienes Codex
Instala Python 3.10+ con Tcl/Tk y Codex CLI. Para Windows, consulta las
instrucciones oficiales del instalador en https://learn.chatgpt.com/docs/cli.
Ubuntu/Debian: instala python3-tk y Codex CLI.
Ejecuta codex login con tu cuenta de ChatGPT, no con una API key.

## Diagnóstico desde terminal
Windows (PowerShell, en la carpeta extraída):
    .\iniciar_windows.bat --demo
    .\iniciar_windows.bat --json
    .\iniciar_windows.bat --interval 120 --alert 3
Linux:
    sh iniciar_linux.sh --demo
    sh iniciar_linux.sh --json
    sh iniciar_linux.sh --interval 120 --alert 3

DEMO muestra datos ficticios (90% y 74%), sin conexión ni historial.
--interval: segundos entre consultas, mínimo 60, por defecto 300.
--alert: caída semanal en puntos porcentuales, por defecto 5.
--no-history: no registra historial de nuevas lecturas.
--codex: ruta al ejecutable si no se encuentra automáticamente.
--json: consulta única sin abrir ventana.
--skin bar o --skin classic: seleccionar máscara inicial.

El aro dorado representa las 5 horas y el turquesa la cuota semanal.
Con 35% o menos cambia a naranja y con 20% o menos cambia a rojo.
Al fallar la conexión se muestra el último dato en gris y un aviso; si no
hubo lectura, se muestran guiones. El menú Detalles contiene las horas
exactas de reinicio y cualquier error. El historial se guarda en
%LOCALAPPDATA%\NewtonUsage\history.jsonl o en ~/.local/state/NewtonUsage/history.jsonl.

## Alcance
Windows: esquinas transparentes mediante Tk. Linux: se conserva el modo sin
marco y superior, pero el gestor de ventanas puede ignorar la prioridad,
y las esquinas pueden verse rectangulares. No hay inicio automático del SO.
La posición no se conserva al cerrar; se puede mover cada vez.
No detecta el modelo seleccionado en ChatGPT.
Probado en Windows con datos simulados y seis pruebas automatizadas, incluido
el protocolo con un servidor simulado. La conexión real ya se comprobó en
v0.1; no se ha vuelto a comprobar en v0.3 ni se ha probado en Linux.


V0.3: renderizado antialias 4x con Pillow, escalado DPI en Windows y tipografía Segoe UI (DejaVu Sans en Linux). El tamaño se expresa en píxeles lógicos en Windows. Se comprobó el renderizador y la ventana con datos simulados; no se ha comprobado esta revisión con una cuenta real ni en Linux.
