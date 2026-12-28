#!/usr/bin/env python3
"""Basic CS2 cheat indicator scanner for Linux. Run: sudo python3 scan.py"""
import os
import sys
import time

KEYWORDS = ("aimbot", "wallhack", "triggerbot", "cheat", "osiris", "cs2-dumper")
IGNORE = ("anticheat", "anti-cheat", "easyanticheat")
OK_PRELOAD = ("gameoverlayrenderer.so", "libgamemodeauto", "mangohud")
RED, RESET = "\033[1;31m", "\033[0m"


def read(path):
    try:
        with open(path, "rb") as f:
            return f.read().decode(errors="replace")
    except OSError:
        return ""


def pids():
    return [p for p in os.listdir("/proc") if p.isdigit() and int(p) != os.getpid()]


def find_cs2():
    return [p for p in pids() if read(f"/proc/{p}/comm").strip() in ("cs2", "cs2.exe")]


def check_game(pid):
    found = []

    # Injected libraries: executable code loaded from unusual places
    for line in read(f"/proc/{pid}/maps").splitlines():
        parts = line.split(maxsplit=5)
        if len(parts) < 6 or "x" not in parts[1]:
            continue
        path = parts[5]
        low = path.lower()
        odd_home = low.startswith("/home/") and ".so" in low and "steam" not in low
        if low.startswith(("/tmp/", "/dev/shm/", "/memfd:")) or odd_home:
            found.append(f"Suspicious code inside CS2: {path}")

    # Debugger or tracer attached
    for line in read(f"/proc/{pid}/status").splitlines():
        if line.startswith("TracerPid:") and line.split()[1] != "0":
            tracer = line.split()[1]
            name = read(f"/proc/{tracer}/comm").strip()
            found.append(f"Process attached to CS2: {name} (PID {tracer})")

    # Forced library loading
    for var in read(f"/proc/{pid}/environ").split("\0"):
        key, _, value = var.partition("=")
        if key in ("LD_PRELOAD", "LD_AUDIT"):
            for lib in value.replace(":", " ").split():
                if not any(ok in lib.lower() for ok in OK_PRELOAD):
                    found.append(f"Unknown {key}: {lib}")
    return found


def check_processes(game_pids):
    found = []
    for pid in pids():
        if pid in game_pids:
            continue
        comm = read(f"/proc/{pid}/comm").strip()
        argv = read(f"/proc/{pid}/cmdline").split("\0")
        # Program name and script name only, to avoid matching browser URLs
        names = [comm] + [a.replace("\\", "/").split("/")[-1] for a in argv[:2]]
        text = " ".join(names).lower()
        if any(k in text for k in KEYWORDS) and not any(i in text for i in IGNORE):
            found.append(f"Cheat-like program running: {comm} (PID {pid})")

        # Another program holding the game's memory open
        try:
            for fd in os.listdir(f"/proc/{pid}/fd"):
                target = os.readlink(f"/proc/{pid}/fd/{fd}")
                if target in [f"/proc/{g}/mem" for g in game_pids]:
                    found.append(f"Reading CS2 memory: {comm} (PID {pid})")
        except OSError:
            pass
    return found


def main():
    if os.geteuid() != 0:
        sys.exit("Run it with sudo: sudo python3 scan.py")
    waiting = False
    try:
        while True:
            game = find_cs2()
            if not game:
                if not waiting:
                    print("CS2 is not running, nothing checked yet. Waiting...")
                    waiting = True
                time.sleep(3)
                continue
            waiting = False
            found = check_processes(game)
            for pid in game:
                found += check_game(pid)
            if found:
                while True:  # spam until Ctrl+C
                    for item in sorted(set(found)):
                        print(f"{RED}!!! CHEATS DETECTED !!! {item}{RESET}", flush=True)
                    time.sleep(0.2)
            time.sleep(3)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
