# NOXcraft | Minecraft Java + Bedrock Network

![NOXcraft banner](assets/noxcraft-banner.svg)

NOXcraft is the server project built on the PECRAFT repository. The current implementation targets **Paper 1.21.1 + Java 21** and keeps Bedrock cross-play optional through Geyser/Floodgate.

## What's in this repository now
- A custom Paper plugin source project: `server/noxcraft/`
- Clickable hub selector inventory and clickable villager world selectors
- `/nox setup` generates starter worlds: hub, SMP, parkour, Build Battle, Lifesteal and RTP
- Starter parkour platforms, eight Build Battle plots and a small Lifesteal arena
- Safe random teleport command
- Lifesteal heart transfer on player kills inside the Lifesteal world
- Built-in sidebar scoreboard and a TAB layout template
- LuckPerms rank setup commands and a curated plugin stack
- NOXcraft banner artwork in `assets/noxcraft-banner.svg`

## Build the custom plugin
Requires Java 21 and Maven:
```bash
cd server/noxcraft
mvn package
```
Copy `target/noxcraft-core-1.0.0.jar` into the server's `plugins/` folder and restart.

## First setup
1. Create a fresh Paper 1.21.1 server on the host and start it once.
2. Install the required plugins from `plugins/NOXCRAFT-PLUGIN-STACK.md` (start with LuckPerms, EssentialsX, Vault, PlaceholderAPI, TAB, WorldGuard and CoreProtect).
3. Build this project with Java 21 + Maven and upload the resulting JAR to `plugins/`.
4. Restart and run `/nox setup` as OP/console.
5. Apply `setup/luckperms-setup.txt` commands in console.
6. Run `op XDM_GAMERX` only after confirming that exact account name.
7. Protect spawns/plots with WorldGuard and test backups before inviting players.

## Ranks
Owner, CoOwner, Admin, Moderator, Helper, Media, VIP, Member. LuckPerms permissions are least-privilege except Owner. OP is granted separately by the console command above.

## Honest status
This repository now includes working source code and configuration templates, but it is **not** a ready-made server archive. Third-party plugin JARs are not redistributed here. The generated worlds are simple starter layouts, not professionally built full maps. The external plugins must be installed and tested on the host. Geyser requires a reachable UDP port. A small free hosting plan will not support 500 heavy mods/plugins; this project intentionally uses a lean curated stack instead of an incompatible 500-item dump.
