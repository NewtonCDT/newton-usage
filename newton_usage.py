"""Newton Usage: read-only Codex quota widget (Python standard library)."""
import argparse
import ctypes
import datetime as dt
import json
import math
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import messagebox
import zipfile
from pathlib import Path

BG, PANEL, FG, MUTED = "#10151f", "#192230", "#edf2f7", "#97a7ba"
GREEN, GOLD, RED, BLUE = "#54d6a0", "#ffc46a", "#ff777d", "#7cb5ff"
APP = "Newton Usage"
INTERVAL = 300
WEEK = 10080
FIVE = 300


def parse_snapshot(result):
    buckets = result.get("rateLimitsByLimitId") or {}
    bucket = buckets.get("codex") or result.get("rateLimits")
    if not isinstance(bucket, dict):
        raise ValueError("No se recibió el límite principal.")
    windows = {}
    for key in ("primary", "secondary"):
        window = bucket.get(key)
        if not isinstance(window, dict):
            continue
        duration = window.get("windowDurationMins")
        used = window.get("usedPercent")
        reset = window.get("resetsAt")
        if duration not in (FIVE, WEEK):
            continue
        if not isinstance(used, (int, float)) or isinstance(used, bool) or not math.isfinite(used):
            continue
        if not 0 <= used <= 100:
            continue
        if not isinstance(reset, (int, float)) or not math.isfinite(reset):
            reset = None
        windows[duration] = {"remaining": 100 - used, "reset": reset}
    if not windows:
        raise ValueError("La respuesta no contiene ventanas de 5 h o 7 días reconocibles.")
    return windows


def query_limits(command=None, timeout=30):
    binary = command or shutil.which("codex")
    if not binary and os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        installed = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "OpenAI" / "Codex" / "bin" / "codex.exe"
        if installed.is_file():
            binary = str(installed)
    if not binary:
        raise RuntimeError("Codex CLI no encontrado. Instálalo y ejecuta codex login.")
    args = [str(binary), "app-server"]
    proc = subprocess.Popen(
        args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0,
    )
    replies = queue.Queue()
    def reader():
        try:
            for line in proc.stdout:
                try:
                    msg = json.loads(line)
                    if isinstance(msg, dict):
                        replies.put(msg)
                except ValueError:
                    pass
        finally:
            replies.put(None)
    threading.Thread(target=reader, daemon=True).start()
    deadline = time.monotonic() + timeout
    def send(msg):
        proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()
    def response(request_id):
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Tiempo de espera agotado.")
            try:
                msg = replies.get(timeout=remaining)
            except queue.Empty:
                raise TimeoutError("Tiempo de espera agotado.") from None
            if msg is None:
                raise RuntimeError("Codex se cerró. Comprueba codex login y la versión instalada.")
            if msg.get("id") != request_id:
                continue
            if "error" in msg:
                raise RuntimeError("Codex rechazó la consulta. Comprueba el inicio de sesión y la versión.")
            return msg.get("result") or {}
    try:
        send({"method": "initialize", "id": 1, "params": {"clientInfo": {
            "name": "newton_usage", "title": APP, "version": "0.4.0"}}})
        response(1)
        send({"method": "initialized", "params": {}})
        send({"method": "account/rateLimits/read", "id": 2})
        return parse_snapshot(response(2))
    finally:
        try:
            proc.stdin.close()
        except (OSError, BrokenPipeError):
            pass
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        proc.stdout.close()


def demo_snapshot():
    now = time.time()
    return {FIVE: {"remaining": 90, "reset": now + 3*3600 + 25*60},
            WEEK: {"remaining": 74, "reset": now + 6*86400 + 10*3600}}


def reset_caption(reset):
    if reset is None:
        return "Reinicio no informado"
    mins = max(0, math.ceil((reset - time.time()) / 60))
    if mins == 0:
        return "Reinicio pendiente de confirmar"
    days, mins = divmod(mins, 1440)
    hours, mins = divmod(mins, 60)
    left = f"{days} d {hours} h" if days else f"{hours} h {mins:02d} min"
    try:
        when = dt.datetime.fromtimestamp(reset).strftime("%d/%m %H:%M")
    except (ValueError, OverflowError, OSError):
        return "Reinicio no válido"
    return f"Reinicia {when} · {left}"


def drop(previous, current):
    if not previous or not current:
        return None
    a, b = previous.get(WEEK), current.get(WEEK)
    if not a or not b or a["reset"] is None or b["reset"] is None:
        return None
    if abs(a["reset"] - b["reset"]) > 60:
        return None
    return a["remaining"] - b["remaining"]


def local_dir():
    base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_STATE_HOME")
    return (Path(base) if base else Path.home() / ".local" / "state") / "NewtonUsage"


def compact_reset(reset):
    if reset is None:
        return "No informado"
    mins = max(0, math.ceil((reset - time.time()) / 60))
    if not mins:
        return "Por confirmar"
    days, mins = divmod(mins, 1440)
    hours, mins = divmod(mins, 60)
    return f"{days} d {hours} h" if days else f"{hours} h {mins:02d} m"


def load_skin():
    try:
        skin = json.loads((local_dir() / "preferences.json").read_text(encoding="utf-8")).get("skin")
        return skin if skin in ("classic", "bar") else "classic"
    except (OSError, ValueError, AttributeError):
        return "classic"


def save_skin(skin):
    if skin not in ("classic", "bar"):
        return
    try:
        folder = local_dir()
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / "preferences.json"
        # Preserve future settings and write atomically in the same directory.
        try:
            prefs = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            prefs = {}
        if not isinstance(prefs, dict):
            prefs = {}
        prefs["skin"] = skin
        tmp = folder / "preferences.tmp"
        tmp.write_text(json.dumps(prefs), encoding="utf-8")
        tmp.replace(target)
    except OSError:
        pass


class Widget:
    WIDTH, HEIGHT = 336, 104
    MASK = "#ff00ff"
    FACE = "#151c20"
    TRACK = "#303a3d"
    TEAL = "#2ee0c2"
    GOLD = "#ffd274"
    def __init__(self, root, args):
        self.root, self.args = root, args
        self.results = queue.Queue()
        self.snapshot = None
        self.last = None
        self.failed = False
        self.busy = False
        self.next_at = 0
        self.alert = ""
        self.threshold = args.alert
        self.top = True
        self.dpi_scale = max(1.0, min(2.0, root.winfo_fpixels("1i")/96)) if os.name == "nt" else 1.0
        self.scale = self.dpi_scale
        self.skin = args.skin or load_skin()
        self.drag = None
        self._render_key = None
        self._photo = None
        root.title(APP)
        root.overrideredirect(True)
        root.resizable(False, False)
        root.attributes("-topmost", True)
        transparent = False
        if os.name == "nt":
            try:
                root.wm_attributes("-transparentcolor", self.MASK)
                transparent = True
            except tk.TclError:
                pass
        self.canvas = tk.Canvas(root, bg=self.MASK if transparent else self.FACE, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.move)
        self.canvas.bind("<ButtonRelease-1>", self.end_drag)
        self.canvas.bind("<Button-3>", self.popup)
        root.bind("<Escape>", lambda e: None)
        self.menu = tk.Menu(root, tearoff=False)
        self.menu.add_command(label="Actualizar ahora", command=self.request)
        self.menu.add_command(label="Detalles y estado", command=self.details)
        self.menu.add_checkbutton(label="Siempre visible", command=self.toggle)
        self.menu_var = tk.BooleanVar(value=True)
        self.menu.entryconfig(2, variable=self.menu_var)
        skins = tk.Menu(self.menu, tearoff=False)
        self.skin_var = tk.StringVar(value=self.skin)
        for label, value in (("Clásico", "classic"), ("Barra delgada", "bar")):
            skins.add_radiobutton(label=label, value=value, variable=self.skin_var,
                                  command=lambda v=value: self.set_skin(v))
        self.menu.add_cascade(label="Diseño", menu=skins)
        sizes = tk.Menu(self.menu, tearoff=False)
        for label, scale in (("Pequeño (85%)", .85), ("Normal (100%)", 1), ("Grande (125%)", 1.25)):
            sizes.add_command(label=label, command=lambda x=scale: self.resize(x))
        self.menu.add_cascade(label="Tamaño", menu=sizes)
        self.menu.add_separator()
        self.menu.add_command(label="Cerrar", command=root.destroy)
        self.place_initial()
        self.draw()
        root.after(150, self.tick)
        self.request()
    def dimensions(self):
        from renderer import SKIN_SIZES
        width, height = SKIN_SIZES[self.skin]
        return round(width*self.scale), round(height*self.scale)

    def place_initial(self):
        w, h = self.dimensions()
        screen = self.root.winfo_screenwidth()
        x = max(0, (screen-w)//2) if self.skin == "bar" else max(0,screen-w-24)
        y = 6 if self.skin == "bar" else 40
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def set_skin(self, skin):
        if skin not in ("classic", "bar") or skin == self.skin:
            return
        self.skin = skin
        self.skin_var.set(skin)
        if not self.args.demo:
            save_skin(skin)
        self.place_initial()
        self.draw()

    def resize(self, scale):
        self.scale = scale*self.dpi_scale
        w, h = self.dimensions()
        self.root.geometry(f"{w}x{h}")
        self.draw()
    def start_drag(self, event):
        self.drag = (event.x_root-self.root.winfo_x(), event.y_root-self.root.winfo_y())
    def move(self, event):
        if self.drag:
            x, y = event.x_root-self.drag[0], event.y_root-self.drag[1]
            if os.name == "nt":
                user32 = ctypes.windll.user32
                user32.GetParent.argtypes = [ctypes.c_void_p]
                user32.GetParent.restype = ctypes.c_void_p
                hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
                user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int,
                                               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
                user32.SetWindowPos(hwnd, None, x, y, 0, 0, 0x0015)
            else:
                self.root.geometry(f"+{max(0,x)}+{max(0,y)}")
    def end_drag(self, event):
        self.drag = None
    def popup(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()
    def toggle(self):
        self.top = self.menu_var.get()
        self.root.attributes("-topmost", self.top)
    def details(self):
        lines = [APP + (" · DEMO" if self.args.demo else "")]
        if self.snapshot:
            for duration, label in ((FIVE, "5 horas"), (WEEK, "Semanal")):
                value = self.snapshot.get(duration)
                if value:
                    lines.append(f"{label}: {value['remaining']:g}% disponible\n{reset_caption(value['reset'])}")
        if self.last:
            lines.append("Última lectura: " + dt.datetime.fromtimestamp(self.last).strftime("%d/%m %H:%M"))
        if self.alert:
            lines.append(self.alert)
        if self.busy:
            lines.append("Consulta en curso.")
        messagebox.showinfo(APP, "\n\n".join(lines), parent=self.root)
    def request(self):
        if self.busy:
            return
        self.busy = True
        def run():
            try:
                data = demo_snapshot() if self.args.demo else query_limits(self.args.codex)
                self.results.put((data, None))
            except Exception as e:
                self.results.put((None, str(e)))
        threading.Thread(target=run, daemon=True).start()
    def log(self, data):
        if self.args.demo or self.args.no_history:
            return
        try:
            folder = local_dir()
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / "history.jsonl").open("a", encoding="utf-8") as file:
                file.write(json.dumps({"at": time.time(), "windows": data}) + "\n")
        except OSError:
            pass
    def draw(self):
        from PIL import ImageTk
        from renderer import render, render_bar
        readings = []
        for duration, label, accent in ((FIVE, "5 horas", self.GOLD), (WEEK, "Semanal", self.TEAL)):
            value=(self.snapshot or {}).get(duration)
            readings.append((label, value["remaining"] if value else None,
                             compact_reset(value["reset"]) if value else "—", accent))
        if self.args.demo:
            status, status_color = "DEMO · datos simulados", self.GOLD
        elif self.failed:
            status, status_color = ("Sin conexión · dato anterior" if self.last else "Sin conexión · ver detalles"), RED
        elif self.alert:
            status, status_color = "Alerta de consumo · ver detalles", self.GOLD
        elif self.busy:
            status, status_color = "Consultando…", MUTED
        elif self.last:
            status, status_color = "Actualizado " + dt.datetime.fromtimestamp(self.last).strftime("%H:%M"), MUTED
        else:
            status, status_color = "Esperando datos…", MUTED
        key=(self.skin,self.scale,tuple(readings),status,status_color,self.failed)
        if key==self._render_key:
            return
        self._render_key=key
        renderer = render_bar if self.skin == "bar" else render
        image=renderer(self.scale,readings,status,status_color,self.failed)
        self._photo=ImageTk.PhotoImage(image)
        self.canvas.delete("all")
        self.canvas.create_image(0,0,anchor="nw",image=self._photo)
    def tick(self):
        try:
            data,err = self.results.get_nowait()
            self.busy = False
            self.next_at = time.monotonic()+self.args.interval
            if err:
                self.failed = True
                self.alert = f"Sin datos nuevos: {err}"
            else:
                decrease = drop(self.snapshot,data)
                self.snapshot, self.last, self.failed = data,time.time(),False
                self.alert = ""
                if decrease is not None and decrease>=self.threshold:
                    self.alert = f"Alerta: caída semanal de {decrease:g} puntos porcentuales."
                    self.root.bell()
                elif data.get(WEEK,{}).get("remaining",100)<=20:
                    self.alert = "Alerta: queda 20% o menos de la cuota semanal."
                self.log(data)
        except queue.Empty:
            pass
        if not self.busy and time.monotonic()>=self.next_at:
            self.request()
        self.draw()
        self.root.after(1000,self.tick)


def main():
    p = argparse.ArgumentParser(description=APP)
    p.add_argument("--skin", choices=("classic", "bar"), help="Diseño inicial (por defecto, el último seleccionado).")
    p.add_argument("--demo", action="store_true", help="Mostrar datos simulados, sin conexión.")
    p.add_argument("--codex", help="Ruta al ejecutable Codex, si no está en PATH.")
    p.add_argument("--interval", type=int, default=INTERVAL, help="Segundos entre consultas (mín. 60).")
    p.add_argument("--alert", type=float, default=5, help="Caída semanal en puntos entre consultas.")
    p.add_argument("--no-history", action="store_true", help="No guardar historial local.")
    p.add_argument("--json", action="store_true", help="Consultar una vez desde la terminal.")
    args = p.parse_args()
    args.interval = max(60, args.interval)
    if not 0 < args.alert <= 100:
        p.error("--alert debe estar entre 0 y 100.")
    if args.json:
        try:
            print(json.dumps(demo_snapshot() if args.demo else query_limits(args.codex), indent=2))
        except Exception as e:
            print(str(e), file=sys.stderr)
            sys.exit(1)
        return
    try:
        from PIL import Image, ImageTk
    except ImportError:
        print("Falta Pillow. Ejecuta: python -m pip install pillow", file=sys.stderr)
        sys.exit(1)
    # Some Windows Python distributions package Tcl/Tk as ZIP libraries.
    # Use a temporary unpacked copy only when the usual paths are absent.
    extracted = None
    if os.name == "nt":
        base = Path(sys.base_prefix) / "tcl"
        tcl_zip = next(iter(base.glob("libtcl*.zip")), None)
        tk_zip = next(iter(base.glob("libtk*.zip")), None)
        if tcl_zip and tk_zip and not os.environ.get("TCL_LIBRARY") and not os.environ.get("TK_LIBRARY"):
            extracted = tempfile.TemporaryDirectory(prefix="newton-tk-")
            for archive in (tcl_zip, tk_zip):
                with zipfile.ZipFile(archive) as source:
                    source.extractall(extracted.name)
            os.environ["TCL_LIBRARY"] = str(Path(extracted.name) / "tcl_library")
            os.environ["TK_LIBRARY"] = str(Path(extracted.name) / "tk_library")
    if os.name == "nt":
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    Widget(root, args)
    root.mainloop()
    if extracted is not None:
        extracted.cleanup()


if __name__ == "__main__":
    main()
