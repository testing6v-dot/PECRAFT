# NOXcraft server pack

This is the NOXcraft implementation layer for the existing PECRAFT repository.

## Target
- Paper 1.21.1, Java 21
- Optional Geyser + Floodgate for Bedrock cross-play
- LuckPerms for rank permissions
- TAB for tab list and scoreboard
- Multiverse-Core for separately managed worlds
- Citizens is optional; the built-in selector menu works without Citizens

## Build the custom plugin
From this directory:
```bash
mvn -q package
```
Copy `target/noxcraft-core-1.0.0.jar` to the server's `plugins/` directory, then restart.

## First setup
1. Install Paper 1.21.1 on Falix and start once.
2. Install the plugins listed in `../../plugins/NOXCRAFT-PLUGIN-STACK.md` from their official pages.
3. Copy the generated JAR to `plugins/`, then restart.
4. Run `/nox setup` once as console or OP. This creates the NOXcraft worlds and a basic generated hub/course/arena layout.
5. Run `/nox setspawn` at your preferred hub spawn if you move it.
6. Run the LuckPerms commands in `../../setup/luckperms-setup.txt` from console.
7. Run `op XDM_GAMERX` in console to grant the requested owner OP status. Verify the exact username before doing this.

## Commands
- `/nox` or `/nox menu`: opens the world selector
- `/nox setup`: creates the starter worlds and simple generated layouts
- `/nox setspawn`: saves current location as hub spawn
- `/nox rtp`: safe random teleport in the RTP world
- `/nox info`: shows server pack status

## Important honest limits
This repository contains original plugin source and text configuration, not prebuilt third-party plugin JARs or full external world downloads. The generated structures are starter layouts, not polished hand-built adventure maps. Test on a backup before opening to players. Geyser requires a reachable UDP port from the host; do not assume Java TCP connectivity also enables Bedrock.
