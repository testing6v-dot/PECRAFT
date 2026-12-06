# NOXcraft plugin-by-plugin review — Paper 1.21.1

This is a configuration/readiness review of the 40 entries in `setup/noxcraft-plugins.json` (16 essential + 24 optional). It is **not** a claim that all 40 have been installed or runtime-tested on Falix. A plugin is only confirmed working after it is loaded on the actual server and its commands/configuration are tested.

## Critical architecture checks before installation

1. **Cracked Java + Geyser/Floodgate + AuthMe is not a safe "just install all three" setup.** Geyser's FAQ warns that offline-mode authenticator plugins are not supported with Geyser. Our current single-Paper plan uses `online-mode=false` for cracked Java and lists AuthMe, while also listing Geyser/Floodgate. Do not open the server publicly until this combination is tested and a supported authentication architecture is chosen. Bedrock support alone does not prove the AuthMe/Floodgate combination works.
2. **Geyser needs a reachable UDP port.** The Java address `noxcraft27.falix.gg` and its Java TCP port do not prove that Falix assigned an exposed UDP port. Configure Geyser's `bedrock.port` to the actual allocated UDP port.
3. **Floodgate's `key.pem` is a secret.** Never put it in GitHub, screenshots, chat, or public files.
4. **The current NOXcraftCore shop and EconomyShopGUI overlap.** Pick one main GUI shop. NOXcraftCore already registers `/shop`; avoid two plugins trying to own the same command.
5. **Do not install every optional plugin at once.** Install in small groups, restart, inspect logs, and test before continuing.

## Essential plugins (16)

| Plugin | Purpose | What must be configured / checked | Readiness |
|---|---|---|---|
| LuckPerms | Ranks and permissions | Create groups; assign only needed nodes; do not give wildcard permissions to staff; verify owner account identity before granting owner/OP. | Required configuration |
| AuthMe Reloaded | Password login for offline-mode Java | Select the Paper 1.21 jar; keep SQLite initially; enable async tasks; set login/register limits and command restrictions; test case-sensitive names and sessions. Do not assume it is compatible with Geyser/Floodgate in this offline-mode design. | Architecture blocker with current cross-play plan |
| EssentialsX | Commands and economy provider | Install the core EssentialsX jar; enable economy; set starting balance, currency name, homes/warps only if not duplicated; Vault hooks into this provider. | Required configuration |
| Vault | Economy/permissions bridge | No standalone economy; must detect EssentialsX economy provider. Confirm NOXcraftCore logs Vault economy=true. | Dependency |
| WorldEdit | Region selection/build tools | Restrict build commands to trusted builders/admins; test wand selection; don't grant broad permissions to helpers. | Required configuration |
| WorldGuard | Lobby and region protection | Define lobby region; deny build/break/place, TNT, fire spread and PvP as intended; explicitly allow NPC/menu interactions; test as non-staff. | Required configuration |
| CoreProtect | Block-change audit and rollback | Keep database defaults unless scale requires tuning; restrict lookup/rollback commands to trusted staff; test rollback in a disposable area. | Required configuration |
| Chunky | World pre-generation | Set world/border and run pre-generation before launch or off-peak; pause if TPS drops; don't generate all worlds simultaneously on a small host. | Operational setup |
| TAB | Tab list, nametags, scoreboard | Apply NOXcraft layout; set group sorting and placeholders; ensure prefixes match LuckPerms; avoid oversized scoreboards on Bedrock. | Config template exists; needs live test |
| PlaceholderAPI | Placeholder expansion | Install only expansions actually used; run `/papi ecloud` only as needed, then `/papi reload`; verify each placeholder in TAB. | Optional expansions |
| Geyser | Bedrock-to-Java protocol bridge | Configure actual UDP bind/port and remote Java address; confirm Falix exposes UDP; test Bedrock client and console limitations. | Requires host UDP allocation |
| Floodgate | Bedrock identity bridge | Set Geyser `auth-type: floodgate`; keep key.pem private; retain username prefix to avoid Java/Bedrock name collisions. | Requires secure key handling and auth test |
| ViaVersion | Newer Java clients on older server | Keep only if newer Java client compatibility is needed; test login and gameplay with intended client versions. | Optional for target version |
| GrimAC | Cheat detection | Use supported build; tune alerts and exemptions; review evidence before punishment; test false positives and performance. | Requires version-specific config |
| PacketEvents | Packet/event library | Install only the version required by the chosen GrimAC/AuthMe features; avoid duplicate or mismatched copies. | Dependency/version check |
| spark | Performance diagnostics | Use on demand for a short profile when lag occurs; do not continuously profile without reason; inspect reports before changing settings. | Ready after install |

## Optional plugins (24)

| Plugin | Purpose | What must be configured / checked | Readiness |
|---|---|---|---|
| ViaBackwards | Older Java clients on newer server | Install only if older clients are desired; pair with ViaVersion and test exact protocol range. | Optional |
| GriefPrevention | Player land claims | Configure claim blocks, trust rules and world list; test overlap with WorldGuard; don't add another claims plugin. | Optional; claims setup |
| Multiverse-Core | Manage multiple worlds | Register existing NOXcraft worlds; set world access/permissions; avoid duplicate world creation or conflicting spawn settings. | Optional; overlaps core world manager |
| FancyNpcs | Configurable NPCs | Create NPCs only if replacing the current built-in selector NPCs; set click actions and permissions; test Bedrock interaction. | Optional; avoid duplicate selectors |
| DecentHolograms | Holograms | Create concise hub labels; restrict edit commands; test text rendering on Bedrock. | Optional |
| DiscordSRV | Discord bridge | Create a dedicated bot; store token only in server config/environment, never GitHub; map channels and permissions; test message filtering. | Needs bot credentials and channel IDs |
| BlueMap | Browser world map | Configure web port, map render limits and world privacy; it can use extra RAM/storage, so skip on a low-resource free host unless needed. | Resource/port check |
| Plan | Player analytics | Choose storage backend and retention; protect web access; avoid publishing private player data. | Optional; web/storage config |
| SkinsRestorer | Skins for offline-mode players | Configure skin source/cache and allowed commands; test with AuthMe and Floodgate names. | Optional; identity compatibility test |
| AuraSkills | Skills/progression | Choose enabled skills, XP sources, caps and world exclusions; disable progression in lobby/parkour if undesired. | Optional; gameplay balancing |
| BeautyQuests | Quests | Create quest chains, NPC triggers, rewards and reset schedule; ensure rewards use the same economy provider. | Needs quest content |
| Jobs Reborn | Jobs/economy progression | Configure jobs, action payouts and world multipliers; balance with EssentialsX economy; prevent AFK farming. | Needs economy balancing |
| PlayerWarps | Player-created warps | Set limits, costs, permissions and safe teleport checks; prevent warps in protected worlds. | Optional; permissions |
| ajLeaderboards | Leaderboards | Select supported stats/placeholders; create displays; check PlaceholderAPI integration and database requirements. | Optional; data-source setup |
| EconomyShopGUI | Alternate GUI shop | Choose this OR NOXcraftCore `/shop`; set prices, categories and economy provider; check command conflict. | Do not install until shop choice |
| QuickShop-Hikari | Player chest shops | Configure shop creation limits, fees, protection and economy; test with claims and WorldGuard. | Optional; economy/claims integration |
| ExcellentCrates | Crates and keys | Configure crate rewards, key acquisition and preview; avoid pay-to-win rewards; test inventory-full cases. | Needs crate content |
| DriveBackupV2 | Backups | Set schedule, retention, and remote/offsite destination; test restore. Local-only backup does not protect against host-account loss. | Needs destination and restore test |
| AdvancedBan | Punishment history | Configure durations, reason templates, staff permissions and appeal path; ensure it is the only punishment manager. | Optional; moderation policy |
| BetterRTP | Random teleport | Set allowed worlds, border, safe Y range and cooldown; exclude hub/build plots/protected claims; test many attempts. | Optional; world config |
| GSit | Social sitting/poses | Set allowed actions and permissions; check interactions in protected lobby. | Optional |
| MiniMOTD | Server-list MOTD | Configure two-line MOTD, icon and player sample; keep formatting compatible with server version. | Optional |
| InventoryRollbackPlus | Inventory recovery | Configure storage and retention; restrict inspect/restore commands to senior staff; test on a disposable player. | Optional; high-trust admin tool |
| Maintenance | Maintenance mode | Configure bypass permission and message; ensure only owner/manager can toggle; test whitelist interaction. | Optional |

## NOXcraftCore integration findings

- The custom core depends on Vault and therefore needs a working economy provider such as EssentialsX.
- The core has its own `/shop`; do not install EconomyShopGUI until we decide which shop is primary.
- The core creates its own worlds and selector villagers. Multiverse-Core and FancyNpcs are optional management/replacement tools, not prerequisites.
- The core's home-radius protection is not a substitute for WorldGuard lobby protection or a complete land-claim system.
- The custom TAB layout is only a starting template; placeholders, group names and Bedrock display must be verified on the live server.
- The core's generated maps are starter layouts, not finished professional maps.

## Safe installation order

1. Back up the current Falix server files and worlds.
2. Confirm exact server software/build is Paper 1.21.1 and Java 21.
3. Resolve the authentication architecture for cracked Java + Bedrock before public launch.
4. Install LuckPerms, EssentialsX, Vault, WorldEdit, WorldGuard and CoreProtect; restart and test.
5. Configure AuthMe only after the Geyser/Floodgate compatibility issue is resolved.
6. Install TAB, PlaceholderAPI, GrimAC/its required dependency and spark; test logs.
7. Configure Geyser/Floodgate only after confirming UDP allocation and the chosen auth architecture.
8. Add optional plugins in small groups; avoid duplicates and test after each group.
9. Run `/plugins`, inspect console startup logs, test each feature with a non-OP account, and restore from a backup if anything fails.

## What is not yet verified

- The Falix server's actual Paper build, Java runtime, allocated UDP port, installed JARs, current plugin configs, and console logs.
- Runtime compatibility of all 40 plugins together.
- Whether every catalogue slug has a current Modrinth release for Paper 1.21.1.
- Whether the offline-mode AuthMe setup can coexist with Geyser/Floodgate on this single-server arrangement.

Do not describe the server as fully secured or all plugins as working until these checks have been completed on Falix.
