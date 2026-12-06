# NOXcraft: curated plugin pack and player engagement

## Why this is not 100 plugins
A server does not become better because its plugins folder is huge. Many plugins duplicate commands, shops, claims, economy or scoreboards; they can conflict and consume RAM/CPU. This repository targets a small free Paper host, so the default pack is the 13-plugin core and 18 optional add-ons. The list is a catalog, not a claim that every plugin is installed.

## Download from official Modrinth releases
From the repository root, with Python 3 installed and internet available:

```bash
python setup/download_plugins.py --core
```

This downloads only versions tagged for Minecraft 1.21.1 and Paper/Bukkit/Spigot into `server/plugins/`. To download the optional catalog too:

```bash
python setup/download_plugins.py --all
```

Do not run `--all` on the live host before reviewing the files. The script skips missing or incompatible releases and never overwrites an existing JAR. Some projects may not publish on Modrinth; install those manually from their official project page only after checking compatibility.

## Player experience: features that give people reasons to return
Build these as positive, optional activities—not pressure or penalties:
- Daily login bonus with a modest cap; missed days do not reset progress.
- Daily and weekly quests across SMP, Parkour and Build Battle.
- Parkour personal bests, checkpoints and rotating courses.
- Build Battle themes, voting, winners board and weekly showcase.
- SMP player shops, jobs, skills, player warps and protected homes.
- Cosmetic unlocks, pets/companions and lobby particle effects.
- Seasonal community events, treasure hunts and community goals.
- Playtime milestones and fair rewards with AFK detection.
- Leaderboards for parkour times, quests completed and builds rated.
- Discord announcements for events and server status.

## Suggested rollout
1. Install core only, boot, check console and `/plugins`.
2. Configure LuckPerms, EssentialsX, Vault and TAB.
3. Protect lobby with WorldGuard; enable CoreProtect before opening.
4. Add cross-play only if the host provides the required UDP port.
5. Add one feature group at a time; back up and test after each restart.
6. Use spark (included with modern Paper builds) to check performance.

## Important
- Paper plugins are not Fabric/Forge client mods.
- Do not install two competing claim plugins, two economy providers, or multiple main shop/crate plugins together.
- This downloader fetches binaries on the machine where it runs; GitHub's text-file API cannot store binary JAR assets.
- It does not install plugins onto Falix automatically. Upload the resulting JARs to the host's `plugins/` folder, then restart.


## Extra quality-of-life and operations features

The optional plugin catalogue now includes these extra candidates (download only if the project has a compatible release for the exact Paper build):
- AdvancedBan: staff punishment history and temporary sanctions. Configure appeal instructions and keep permissions restricted.
- BetterRTP: safe random teleport destinations; exclude the lobby, claims, and protected regions.
- GSit: harmless social sitting/poses.
- MiniMOTD: a clean server-list MOTD and player-count presentation.
- InventoryRollbackPlus: investigate accidental item loss; restrict rollback tools to senior staff and test on a backup.
- Maintenance: controlled maintenance mode for updates.
- spark: diagnose lag and timings; do not leave expensive profiling running unnecessarily.
- PacketEvents: packet/event library required by some versions/configurations of anti-cheat plugins. Follow GrimAC's current dependency instructions and avoid duplicate incompatible versions.

These are catalogue entries, not proof that every JAR is downloaded or installed. The automated downloader skips unavailable/incompatible Modrinth releases. Review dependencies and test one category at a time. Avoid installing two plugins that do the same job (especially punishment, RTP, claims, or shops).
