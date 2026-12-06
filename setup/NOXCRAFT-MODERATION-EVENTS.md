# NOXcraft moderation, ban appeals and events

## New NOXcraftCore commands
- `/rules` — review the current rules.
- `/noxban <player> <reason>` — staff ban with a required reason. The player sees the reason and the NOXcraft Discord invite, and is told to open an appeal ticket.
- `/noxevent setspawn` — save the event join point (stand at the desired location first).
- `/noxevent start <event name>` — announce an event.
- `/noxevent join` — teleport to the saved event location while an event is active.
- `/noxevent info` — show the active event.
- `/noxevent stop` — end the event.

## LuckPerms permissions
Grant only to trusted staff:
- `noxcraft.ban` — use /noxban.
- `noxcraft.event.admin` — configure and start/stop events.
- `grim.alerts` — receive GrimAC alerts (verify the installed GrimAC release's permission node).
- `noxcraft.admin` — existing NOXcraft world setup and spawn tools.

Example (replace OWNER_NAME with the exact in-game account):
```
lp user OWNER_NAME permission set noxcraft.ban true
lp user OWNER_NAME permission set noxcraft.event.admin true
lp user OWNER_NAME permission set grim.alerts true
lp user OWNER_NAME permission set noxcraft.admin true
```

## Anti-cheat review
GrimAC is the detection system; NOXcraftCore does not invent a cheat detector. Configure GrimAC notifications for trusted staff and review the alert context before punishing. Lag, unusual ping, legitimate movement and edge cases can produce false positives. Do not automatically ban on one alert. Record the player, time, world, alert type and staff decision in the moderation log.

## Ban appeals
Ban message uses the Discord invite supplied by the owner:
https://discord.gg/jPTt7zrmxk

The message asks the banned player to join Discord and open a ticket. It does not automatically create a Discord ticket channel. That automation requires a configured Discord ticket bot and its permissions; it is intentionally left for the separate Discord phase.

## Rules persistence and registration
Accepted rules are saved in `plugins/NOXcraftCore/rules.yml` by player UUID and rules version. A player who accepted version 1 is not shown the menu again unless RULES_VERSION is incremented.
When AuthMe is installed, the core polls AuthMe's API and opens the rules menu only after AuthMe reports the player authenticated. If AuthMe is absent, the menu is opened after the normal server join event. This does not integrate arbitrary third-party registration plugins automatically.
Important: AuthMe plus Geyser/Floodgate in offline-mode needs a separately verified authentication design. Do not assume this combination works. Test Java and Bedrock login separately before public launch.

## New events world
Run `/nox setup` with the required admin permission to create/check `nox_events`. The lobby menu includes an Events entry. Set the event spawn with `/noxevent setspawn` and then start events using the commands above.

## Deployment status
These features are committed to the repository source. They are not live on Falix until the latest NOXcraftCore JAR is built, downloaded, uploaded into `plugins/`, and the server is restarted and tested. Back up the server and all world folders before moving from 1.21.1 to 26.3. Minecraft/Paper world upgrades are not safely reversible.
