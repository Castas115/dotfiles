#!/usr/bin/env python3
"""
Polls Hyprland clients and re-centers any window that ends up fully off
every monitor's visible area. Written for VerilUOC/Logisim (class
com-cburch-logisim-Main), whose dialogs sometimes place themselves at
stale negative/huge coordinates left over from a different monitor
layout (login confirmations, "Mensaje", "Guardar Ejercicio", etc.).

Polling instead of reacting to openwindow/movewindow IPC events on
purpose: some of these dialogs are shown by reusing/re-displaying an
existing window rather than creating a fresh one, which doesn't always
emit those events, so event-driven fixing silently missed them.
"""
import json
import subprocess
import time

TARGET_CLASSES = {"com-cburch-logisim-main"}
POLL_SECONDS = 0.5


def get_monitors():
    out = subprocess.check_output(["hyprctl", "monitors", "-j"])
    return [(m["x"], m["y"], m["width"], m["height"]) for m in json.loads(out)]


def get_clients():
    out = subprocess.check_output(["hyprctl", "clients", "-j"])
    return json.loads(out)


def is_offscreen(x, y, w, h, monitors):
    for (mx, my, mw, mh) in monitors:
        if x < mx + mw and x + w > mx and y < my + mh and y + h > my:
            return False
    return True


def main():
    while True:
        try:
            monitors = get_monitors()
            clients = get_clients()
            for c in clients:
                if c.get("class", "").lower() not in TARGET_CLASSES:
                    continue
                x, y = c["at"]
                w, h = c["size"]
                if is_offscreen(x, y, w, h, monitors):
                    mx, my, mw, mh = monitors[0]
                    nx = mx + max(0, (mw - w) // 2)
                    ny = my + max(0, (mh - h) // 2)
                    subprocess.run(
                        [
                            "hyprctl",
                            "dispatch",
                            "movewindowpixel",
                            f"exact {nx} {ny},address:{c['address']}",
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
        except Exception:
            pass
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
