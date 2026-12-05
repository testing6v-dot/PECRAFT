# NOXcraft plugin stack (curated, not 500 random jars)

Install matching releases for the exact Paper build. Do not install every optional plugin at once on a small free host.

## Core / world management
- [Multiverse-Core](https://modrinth.com/plugin/multiverse-core) — world management
- [Citizens](https://www.spigotmc.org/resources/citizens.13811/) — optional physical NPCs; the built-in clickable inventory selector works without it
- [WorldEdit](https://modrinth.com/plugin/worldedit) — build editing
- [WorldGuard](https://modrinth.com/plugin/worldguard) — region protection
- [CoreProtect](https://modrinth.com/plugin/coreprotect) — block/action rollback
- [Chunky](https://modrinth.com/plugin/chunky) — controlled pre-generation

## Cross-play / compatibility
- [Geyser](https://geysermc.org/download)
- [Floodgate](https://geysermc.org/download)
- [ViaVersion](https://viaversion.com/)
- [ViaBackwards](https://viaversion.com/) — optional older Java client support

## Ranks / UI / economy
- [LuckPerms](https://luckperms.net/download) — groups and permissions
- [EssentialsX](https://essentialsx.net/downloads.html) — homes, warps and basic commands
- [Vault](https://www.spigotmc.org/resources/vault.34315/) — economy bridge
- [PlaceholderAPI](https://www.spigotmc.org/resources/placeholderapi.6245/) — placeholders
- [TAB](https://www.spigotmc.org/resources/tab-1-5-8.57806/) — tab list, nametags and scoreboard
- [EconomyShopGUI](https://www.spigotmc.org/resources/economyshopgui.69927/) — GUI shop
- [QuickShop-Hikari](https://www.spigotmc.org/resources/quickshop-hikari.100125/) — player shops
- [ExcellentCrates](https://www.spigotmc.org/resources/excellentcrates.48732/) — crates and keys

## Gameplay / modes
- [Parkour](https://www.spigotmc.org/resources/parkour.2379/) — parkour courses
- [Skript](https://github.com/SkriptLang/Skript) — optional custom event scripting
- [BeautyQuests](https://www.spigotmc.org/resources/beautyquests.39255/) — quests
- [AuraSkills](https://www.spigotmc.org/resources/auraskills.81069/) — skills progression
- [PlayerWarps](https://www.spigotmc.org/resources/playerwarps.66667/) — player warps
- [ ajLeaderboards ](https://www.spigotmc.org/resources/ajleaderboards.85548/) — leaderboards (verify current release)
- [PlaceholderAPI](https://www.spigotmc.org/resources/placeholderapi.6245/) — shared placeholders

## Administration / diagnostics
- [spark](https://spark.lucko.me/) — performance profiling
- [GrimAC](https://github.com/GrimAnticheat/Grim) — anti-cheat; test false positives and Bedrock compatibility
- [Plan](https://www.spigotmc.org/resources/plan-player-analytics.32536/) — player analytics
- [LiteBans](https://www.spigotmc.org/resources/litebans.3715/) — bans/mutes (paid)
- [AdvancedBan](https://www.spigotmc.org/resources/advancedban.8695/) — moderation alternative
- [AuthMeReloaded](https://www.spigotmc.org/resources/authmereloaded.6269/) — only for offline-mode networks; do not disable online authentication on a standalone server
- [DriveBackupV2](https://www.spigotmc.org/resources/drivebackupv2.79519/) — backups

## Important
- This list is a curated shortlist, not installed binaries. Download only from each project's official page and verify the Minecraft version and license.
- Do not install duplicate alternatives together (for example, two economy shop plugins or two ban managers).
- A free host with 3GB RAM cannot comfortably run 30 heavy plugins, let alone 500. Start with core essentials, measure with spark, then add features.
- Paper plugins are not Forge/Fabric client mods. A 500-mod client modpack is a separate project and needs a compatible mod loader and host.
