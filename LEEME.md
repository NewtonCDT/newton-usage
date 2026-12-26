# Newton Usage — clásico y barra delgada

La misma consulta de límites de Codex CLI de v0.1, con una interfaz horizontal
de 336 × 104 píxeles en modo Clásico o 350 × 28 píxeles en Barra delgada, esquinas redondeadas y sin barra de título. El modo
Siempre visible está activado al iniciar.

## Actualizar desde una versión anterior
1. Cierra el widget anterior.
2. Extrae todos los archivos del ZIP en una carpeta nueva.
3. Si falta Pillow, instálalo con `python -m pip install pillow` (en Linux, usa un entorno virtual o los paquetes del sistema indicados abajo). En Windows abre iniciar_windows.bat; en Linux ejecuta:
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
Ubuntu/Debian: instala Codex CLI y las dependencias gráficas. En Ubuntu 24.04 se validó el uso de los paquetes del sistema:

    sudo apt install python3-tk python3-pil.imagetk

Como alternativa, puedes usar un entorno virtual con Pillow instalado desde `requirements.txt`.

Ejecuta `codex login` con tu cuenta de ChatGPT, no con una API key. Si ya estás autenticado, omite este paso.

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

## Validación en Linux — v0.4.0

El 26 de diciembre de 2026 se validó Newton Usage v0.4.0 en Ubuntu 24.04, GNOME / Wayland, Python 3.12.3, Pillow 10.2.0 y Codex CLI 0.155.1.

- Se ejecutaron ambos modos de demostración y se confirmó visualmente la Barra delgada.
- La consulta real autenticada con `--json` fue exitosa. Los porcentajes de las ventanas de cinco horas y semanal coincidieron con los del widget en modo normal.
- Las nueve pruebas automatizadas fueron aprobadas.
- No se modificó el código fuente. Solo fue necesario instalar la dependencia gráfica faltante, `python3-pil.imagetk`.

Windows había sido probado previamente con datos simulados. La validación en Linux corresponde a la configuración indicada; aún falta comprobar exhaustivamente el comportamiento siempre visible entre aplicaciones, múltiples monitores y otros entornos de escritorio.

V0.3 incorporó renderizado antialias 4x con Pillow, escalado DPI en Windows y tipografía Segoe UI (DejaVu Sans en Linux). El tamaño se expresa en píxeles lógicos en Windows.

Versión validada: [v0.4.0 – Slim Bar](https://github.com/NewtonCDT/newton-usage/releases/tag/v0.4.0) (versión preliminar).
