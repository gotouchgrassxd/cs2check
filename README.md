# cs2check

A basic terminal scanner that looks for signs of cheating in CS2 on Linux.

## Usage

```bash
git clone https://github.com/gotouchgrassxd/cs2check.git && cd cs2check && sudo python3 scan.py
```

Start it and leave it running while you play. Press Ctrl+C to stop.

## What it checks

- Suspicious libraries loaded into CS2
- Debuggers or other programs attached to the game's memory
- Unknown forced library loading (LD_PRELOAD, LD_AUDIT)
- Running programs with cheat-like names

## Results

- CS2 not running: it says it's waiting and checks nothing yet.
- Nothing found: no further output.
- Something found: red warnings repeat until you stop it.

## Limitations

This cannot detect every cheat. Renamed or private cheats, kernel cheats,
hardware (DMA) cheats, second-PC setups and Windows dual boots can be missed.
No warning does not prove a player is clean, and a warning can be a false alarm.

## Privacy

The script needs sudo to inspect running programs. It reads process information
on your computer, sends nothing over the network and saves no files.
Read the code before running it.
