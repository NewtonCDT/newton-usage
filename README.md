# Newton Usage

A small, always-on-top desktop monitor for the remaining shared ChatGPT/Codex usage allowance. Developed by **Newton Labs SpA**.

![Newton Usage classic widget, simulated readings](assets/preview.png)

![Newton Usage slim bar, simulated readings](assets/preview-bar.png)

[Instrucciones en español](LEEME.md)

## Features

- Displays available five-hour and weekly allowance (where reported by Codex), and reset countdowns.
- Two borderless skins: Classic (336 × 104 logical pixels) and Slim bar (350 × 28 logical pixels).
- Refreshes every five minutes by default; a right-click menu offers manual refresh, size, always-on-top and exit.
- Warns of rapid weekly usage decreases and low remaining allowance.
- Stores only timestamped quota readings and reset times locally; disable with `--no-history`.
- Uses the documented Codex App Server `account/rateLimits/read` request. It does not send model prompts or require API keys.

## Install / run

Prerequisites: Python 3.10+ with Tkinter, Pillow and Codex CLI logged in with your ChatGPT account.
See the [official CLI instructions](https://learn.chatgpt.com/docs/cli) and [App Server documentation](https://learn.chatgpt.com/docs/app-server).

Windows (PowerShell):

    python -m pip install -r requirements.txt
    codex login
    .\iniciar_windows.bat

Linux (Ubuntu/Debian example):

    sudo apt install python3-tk python3-venv
    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    codex login
    sh iniciar_linux.sh

On Ubuntu 24.04, the system Python packages are also a tested working setup (no virtual environment required):

    sudo apt install python3-tk python3-pil.imagetk
    sh iniciar_linux.sh --skin bar

Choose one dependency installation approach (virtual environment or system packages).

If Codex CLI is already authenticated, skip the login step. Install Codex CLI separately if needed.

To preview without contacting your account, run the launcher with `--demo`.
To query once without a GUI, use `--json`. Other options: `--interval 120`, `--alert 3`, `--codex PATH`, `--no-history`.

Drag the widget to move it. Right-click → Diseño → Barra delgada to select the slim bar; Clásico restores the original skin. The selection is saved locally (not in demo mode). Launch with `--skin bar` or `--skin classic` to override it. The bar starts at the top center; drag it into an unused section of a window title bar. It overlays, rather than attaches to, application windows.

## Privacy and limitations

Newton Usage is an independent, unofficial project and is not affiliated with or endorsed by OpenAI.
It uses the local Codex CLI authentication context, but does not store or read credential files itself.
It records no conversation content. The local history contains timestamps, reported remaining percentages and resets only. It is not uploaded by the widget.

The app does not identify the model selected on another device or estimate billable tokens.
It does not invent missing quota windows or reset times. A failed refresh is visibly marked.
Rounded corners and always-on-top behavior on Linux depend on the window manager. Multi-monitor positioning and persistent always-on-top behavior across applications have not yet been fully validated.

## Platform validation

On 26 December 2026, v0.4.0 was validated on Ubuntu 24.04 (GNOME / Wayland), Python 3.12.3, Pillow 10.2.0 and Codex CLI 0.155.1.

- Both demo launch modes were exercised; the Slim Bar was visually confirmed.
- The authenticated `--json` query succeeded, and the live Slim Bar displayed the same five-hour and weekly remaining allowances.
- All nine automated tests passed on Linux.
- No source-code changes were required; the missing system dependency was `python3-pil.imagetk`.

Windows had previously been tested with simulated data. Linux validation applies to the configuration above, not to every distribution or desktop environment.

## Tests

    python -m unittest -v

Tests are local and use a simulated app server, not an authenticated account.

Current preview: [**v0.4.0**](https://github.com/NewtonCDT/newton-usage/releases/tag/v0.4.0); the published v0.3.0 release remains available.
Feedback and reproducible issues are welcome. Please never include account credentials or private conversation content in issues.
