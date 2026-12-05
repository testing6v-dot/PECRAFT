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


## NOXcraft security baseline (apply before opening to everyone)

### 1. Server identity and access
- Keep `online-mode=true` in `server.properties` for Java authentication. Do not switch it off to make joining easier.
- Keep `white-list=true` while configuring. Add only trusted testers, test, then decide when to open the server.
- Never publish the hosting-panel password, SFTP credentials, console access, RCON password, bot tokens, or database credentials.
- Enable two-factor authentication on the hosting account and GitHub account. Use unique passwords.
- Keep RCON disabled unless you genuinely need it. If enabled, use a long unique password and never expose its port publicly.
- Do not install JAR files sent in DMs or from random download sites. Use official project pages and verify the Minecraft/Paper version.

### 2. Permissions: least privilege
- Keep only the actual owner as OP. Do not OP moderators, helpers, builders, or friends for convenience.
- Use LuckPerms groups. Give each staff rank only the commands needed for its job.
- Remove wildcard permissions from ordinary staff. Reserve `*`, `noxcraft.*`, `minecraft.command.op`, and console-level access for the owner only.
- Separate builder permissions from moderation permissions. Test every rank using a non-OP account.
- Review staff membership and permissions regularly; remove access immediately when a staff member leaves.

### 3. Lobby and world protection
- Define WorldGuard regions for the whole lobby and each protected waiting area, not just the spawn point.
- Deny building, block breaking, PvP, fire spread, TNT, and mob griefing in public hub regions.
- Keep NPC/menu interactions working: do not blindly deny all interaction. Test NPCs, signs, buttons, portals, and menus as a normal player.
- Use a single claims system for SMP land. Avoid stacking multiple claim plugins with overlapping protection.
- Keep CoreProtect enabled and verify that staff know how to inspect and roll back griefing.

### 4. Chat and account abuse
- Configure a chat moderation plugin with spam cooldowns, repeated-message limits, link/invite controls, and clear staff escalation.
- Do not automatically punish solely from one anti-cheat alert. Review evidence and use graduated, appealable moderation.
- Keep Discord permissions separate from Minecraft permissions; linking accounts must not grant OP or admin automatically.
- Do not collect players' real names, passwords, phone numbers, or other unnecessary personal information.

### 5. Backups and recovery
- Back up worlds, plugin configs, and player data on a schedule. Keep more than one restore point.
- Store at least one backup away from the game server/hosting account if the host supports it.
- Test restoring a backup on a separate test instance. A backup that has never been restored is unproven.
- Before updating Paper or plugins: take a backup, update a small group, check logs, then proceed.

### 6. Safe rollout checklist
- [ ] Keep whitelist on during setup.
- [ ] Confirm `online-mode=true`.
- [ ] Confirm RCON is off unless required.
- [ ] Enable 2FA on host and GitHub.
- [ ] Only owner is OP.
- [ ] Test every LuckPerms rank with a non-OP account.
- [ ] Test lobby protection and all NPC/menu interactions.
- [ ] Test CoreProtect rollback on a disposable test block/area.
- [ ] Create a backup and successfully restore it to a test server.
- [ ] Check startup logs for plugin errors before inviting players.

**Important:** NOXcraftCore's small home-radius protection is not a replacement for WorldGuard or a full claims plugin. GrimAC is one layer, not a guarantee against cheating. Security depends on correct host settings, plugin configuration, permissions, updates, and tested backups.
