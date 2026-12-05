# NOXcraft implementation status

This repository is a starter implementation, not a pre-hosted server and not a 500-mod pack.

## Included in this commit
- NOXCore Paper plugin source: world-selector GUI, /nox, /lobby, /rtp, /nox setlobby, /nox reload.
- Configurable tab header/footer.
- Configurable sidebar scoreboard.
- Configurable RTP world, radius and safe-location checks.
- Basic permissions declared in plugin.yml.

## Still needs to be done in the Falix panel
1. Install a compatible Paper/Purpur server build.
2. Build NOXCore with Java 21 and Maven: `mvn -f plugins/NOXCore/pom.xml package`.
3. Upload `plugins/NOXCore/target/noxcore-1.0.0.jar` into the server's `plugins/NOXCore.jar` path (or use the host's plugin upload UI).
4. Start once, then configure/import actual worlds named lobby, smp, parkour, buildbattle and hearts.
5. Set lobby spawn in-game with `/nox setlobby`.
6. Install compatible third-party plugins from their official project pages as listed in PLUGIN-STACK.md.
7. Run `op XDM_GAMERX` in the server console only after confirming this is the intended owner account.
8. Configure LuckPerms ranks and permissions using RANKS.md.
9. Test all commands and menus from Java and Bedrock before public launch.

## Not included / not yet verified
- No compiled JAR is committed.
- No prebuilt world map files are included; world folders must be created/imported.
- Citizens NPC entities are not automatically spawned by this plugin; the GUI selector is included. Citizens setup is documented separately.
- No third-party plugin JARs are bundled.
- No 500 mods/plugins. Paper is a plugin server, not a Forge/Fabric modpack.
- No live server IP or 24/7 uptime is created by this repository.
