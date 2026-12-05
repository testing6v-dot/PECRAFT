# NOXcraft | Minecraft Java + Bedrock Network

![NOXcraft banner](assets/noxcraft-banner.svg)

NOXcraft is a multi-world Paper server project. Target: **Paper 1.21.1 + Java 21**. Bedrock cross-play is optional through Geyser + Floodgate.

## Implemented in the custom core source
- /nox menu: clickable world selector; /nox setup creates/checks starter worlds.
- Starter worlds: Lobby, SMP, Parkour, Build Battle plots, Lifesteal and RTP.
- Clickable inventory navigation; starter parkour route and Build Battle plots.
- Safe random teleport attempts in the dedicated RTP world.
- Lifesteal heart transfer on player kills inside the Lifesteal world.
- Five saved home slots per player: /sethome 1-5, /home 1-5, /homes, /delhome 1-5.
- Home-area protection: other players cannot break/place/interact with blocks in a saved home zone.
- /shop player shop uses Vault economy; /adminshop is free for authorized staff.
- /eco give|take|set staff economy commands.
- TAB layout and scoreboard template, LuckPerms rank setup, and a custom banner SVG.

## Ranks configured in setup instructions
Owner, Co-Owner, Manager, Admin, Moderator, Helper, Media, VIP, Default.
The setup script assigns XDM_GAMERX the Owner group and OP only when the operator runs the listed console commands after verifying the username.

## Build the custom plugin
Requires Java 21 and Maven:
    cd server/noxcraft
    mvn package
Upload target/noxcraft-core-1.1.0.jar to the server's plugins/ folder and restart.

## Required integrations
- Vault + EssentialsX: player shop and economy provider.
- LuckPerms: ranks and permissions.
- TAB: tab list and scoreboard configuration.
- WorldGuard: protect the complete lobby and public build areas.
- CoreProtect: block-change logging and staff investigation.
- Geyser + Floodgate: optional Bedrock access; host must expose the required UDP port.

## Honest status
This is a source/configuration project, not a ready-made server archive. Third-party plugin JARs and world saves are not bundled. Starter worlds are generated in-game and are not professionally hand-built maps. Home protection in NOXcraftCore is a basic starter zone; use WorldGuard for full spawn/region protection. The project intentionally uses a curated lightweight plugin stack rather than claiming to bundle 500 incompatible mods.
