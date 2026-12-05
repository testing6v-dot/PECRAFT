# NOXcraft commands and first-run setup
# Run from the server console unless marked as in-game.

## Required plugins
# Paper 1.21.1 + Java 21
# Install Vault + EssentialsX (economy), LuckPerms, TAB, WorldGuard and CoreProtect.
# Vault alone is not an economy provider; EssentialsX supplies the economy.

## Build custom core
# From server/noxcraft:
mvn package
# Upload target/noxcraft-core-1.1.0.jar to /plugins/ and restart.

## Owner bootstrap (verify exact username before running)
lp creategroup owner
lp group owner setweight 1000
lp group owner meta setprefix 100 "&8[&6&lOWNER&8] &6"
lp group owner permission set noxcraft.* true
lp user XDM_GAMERX parent set owner
op XDM_GAMERX

## Staff ranks
lp creategroup coowner
lp creategroup manager
lp creategroup admin
lp creategroup moderator
lp creategroup helper
lp creategroup media
lp creategroup vip
lp group coowner setweight 900
lp group manager setweight 800
lp group admin setweight 700
lp group moderator setweight 600
lp group helper setweight 500
lp group media setweight 400
lp group vip setweight 200
lp group coowner meta setprefix 90 "&8[&5&lCO-OWNER&8] &5"
lp group manager meta setprefix 80 "&8[&d&lMANAGER&8] &d"
lp group admin meta setprefix 70 "&8[&c&lADMIN&8] &c"
lp group moderator meta setprefix 60 "&8[&9&lMOD&8] &9"
lp group helper meta setprefix 50 "&8[&b&lHELPER&8] &b"
lp group media meta setprefix 40 "&8[&d&lMEDIA&8] &d"
lp group vip meta setprefix 20 "&8[&6&lVIP&8] &6"
lp group default meta setprefix 10 "&8[&7PLAYER&8] &7"
lp group admin permission set noxcraft.admin true
lp group admin permission set noxcraft.adminshop true
lp group admin permission set noxcraft.economy true
lp setdefaultgroup default

## In-game commands
/nox setup
/nox menu
/nox rtp
/sethome 1
/home 1
/homes
/delhome 1
/shop
/adminshop
/eco give <player> <amount>
/eco take <player> <amount>
/eco set <player> <amount>

## Protection notes
- Five home slots per player, numbered 1 to 5.
- Each saved home reserves a 17x13x17 protection zone around its location.
- Other players cannot place/break blocks or interact with blocks inside that zone.
- The home owner and users with noxcraft.bypass.protection can build there.
- This is a starter protection layer, not a replacement for WorldGuard region protection.
- Protect the whole lobby with WorldGuard before opening the server publicly.
- Back up the server before installing/upgrading plugins.
