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
Windows is the tested desktop platform; rounded corners and always-on-top behavior on Linux depend on the window manager. Linux desktop testing is pending.

## Tests

    python -m unittest -v

Tests are local and use a simulated app server, not an authenticated account.

Current development: **v0.4.0** (preview); the published v0.3.0 release remains available.
Feedback and reproducible issues are welcome. Please never include account credentials or private conversation content in issues.
