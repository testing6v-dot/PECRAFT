# Protecting NOXcraft public areas with WorldGuard

NOXcraftCore home protection protects the small radius around each saved home. Use WorldGuard for the entire lobby, parkour hub, and Build Battle waiting area.

## Lobby protection
1. Install WorldEdit and WorldGuard for the exact Paper version, then restart.
2. Join as an operator and stand at one bottom corner of the lobby.
3. Run //wand. Left-click the first corner and right-click the opposite top corner.
4. Run these commands:

/rg define nox-lobby
/rg flag nox-lobby build deny
/rg flag nox-lobby block-break deny
/rg flag nox-lobby block-place deny
/rg flag nox-lobby pvp deny
/rg flag nox-lobby mob-spawning deny
/rg flag nox-lobby creeper-explosion deny
/rg flag nox-lobby tnt deny
/rg flag nox-lobby fire-spread deny

5. Test with a non-staff account: it should not be able to place/break blocks in the lobby.
6. Do not set the global interact flag to deny unless you have tested that your menu NPCs and selector interactions still work.

## Staff investigation / anti-cheat stack
- GrimAC: movement/combat cheat detection alerts; review alerts before punishing.
- CoreProtect: inspect who changed blocks and roll back griefing.
- Plan: player activity and session analytics.
- spark: performance profiler for lag investigation.
- LuckPerms: least-privilege staff permissions and audit-friendly rank management.

These are separate third-party plugins and must be installed from their official project pages for the server's exact Minecraft version. NOXcraft does not bundle their JAR files.
