package net.noxcraft.core;

import java.time.LocalDate;
import java.util.concurrent.ThreadLocalRandom;
import org.bukkit.Bukkit;
import org.bukkit.ChatColor;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;
import org.bukkit.scoreboard.DisplaySlot;
import org.bukkit.scoreboard.Objective;
import org.bukkit.scoreboard.Scoreboard;

public final class NOXCore extends JavaPlugin implements Listener {
    private static final String MENU = "NOXcraft | Worlds";

    @Override public void onEnable() {
        saveDefaultConfig();
        Bukkit.getPluginManager().registerEvents(this, this);
        new BukkitRunnable() {
            @Override public void run() {
                for (Player player : Bukkit.getOnlinePlayers()) {
                    updateTab(player);
                    if (getConfig().getBoolean("scoreboard.enabled", true)) updateScoreboard(player);
                }
            }
        }.runTaskTimer(this, 20L, 40L);
        getLogger().info("NOXCore enabled. Configure worlds and permissions before opening the server.");
    }

    private String color(String s) { return ChatColor.translateAlternateColorCodes('&', s == null ? "" : s); }
    private String msg(String key) { return color(getConfig().getString("messages.prefix", "&8[&6NOX&8] ") + getConfig().getString("messages." + key, "")); }
    private String replace(String s, Player p) {
        return color(s.replace("%player%", p.getName()).replace("%online%", String.valueOf(Bukkit.getOnlinePlayers().size()))
            .replace("%date%", LocalDate.now().toString()).replace("%rank%", p.isOp() ? "Owner/Admin" : "Player"));
    }
    private void updateTab(Player p) {
        p.setPlayerListHeaderFooter(replace(getConfig().getString("tab.header", ""), p), replace(getConfig().getString("tab.footer", ""), p));
    }
    private void updateScoreboard(Player p) {
        Scoreboard board = Bukkit.getScoreboardManager().getNewScoreboard();
        Objective obj = board.registerNewObjective("nox", "dummy", color(getConfig().getString("scoreboard.title", "&6&lNOXCRAFT")));
        obj.setDisplaySlot(DisplaySlot.SIDEBAR);
        var lines = getConfig().getStringList("scoreboard.lines");
        int score = lines.size();
        for (String line : lines) {
            String rendered = replace(line, p);
            if (rendered.length() > 40) rendered = rendered.substring(0, 40);
            obj.getScore(rendered + ChatColor.values()[score % ChatColor.values().length]).setScore(score--);
        }
        p.setScoreboard(board);
    }
    private void openMenu(Player p) {
        Inventory inv = Bukkit.createInventory(null, 27, color(getConfig().getString("menu.title", MENU)));
        add(inv, 11, Material.GRASS_BLOCK, getConfig().getString("menu.items.smp", "&bSMP"), "smp");
        add(inv, 13, Material.COMPASS, getConfig().getString("menu.items.lobby", "&aLOBBY"), "lobby");
        add(inv, 15, Material.FEATHER, getConfig().getString("menu.items.parkour", "&dPARKOUR"), "parkour");
        add(inv, 21, Material.BRICKS, getConfig().getString("menu.items.buildbattle", "&eBUILD BATTLE"), "buildbattle");
        add(inv, 23, Material.GOLDEN_APPLE, getConfig().getString("menu.items.hearts", "&cHEARTS CHALLENGE"), "hearts");
        p.openInventory(inv);
    }
    private void add(Inventory inv, int slot, Material material, String name, String target) {
        ItemStack item = new ItemStack(material);
        ItemMeta meta = item.getItemMeta();
        meta.setDisplayName(color(name));
        meta.setLocalizedName("nox:" + target);
        item.setItemMeta(meta);
        inv.setItem(slot, item);
    }
    @EventHandler public void onMenuClick(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player p) || e.getView().getTitle() == null) return;
        if (!ChatColor.stripColor(e.getView().getTitle()).contains("NOXcraft")) return;
        e.setCancelled(true);
        ItemStack item = e.getCurrentItem();
        if (item == null || !item.hasItemMeta() || item.getItemMeta().getLocalizedName() == null) return;
        String key = item.getItemMeta().getLocalizedName().replace("nox:", "");
        teleportToWorld(p, key);
    }
    private void teleportToWorld(Player p, String name) {
        World world = Bukkit.getWorld(name);
        if (world == null) { p.sendMessage(color("&cWorld '" + name + "' is not loaded. Create/import it and set its spawn first.")); return; }
        Location target = world.getSpawnLocation();
        p.teleportAsync(target);
        p.sendMessage(color("&aSending you to &e" + name + "&a..."));
    }
    private boolean randomTeleport(Player p) {
        String worldName = getConfig().getString("rtp.world", "smp");
        World world = Bukkit.getWorld(worldName);
        if (world == null) { p.sendMessage(msg("rtp-missing")); return true; }
        int min = Math.max(100, getConfig().getInt("rtp.min-radius", 500));
        int max = Math.max(min + 1, getConfig().getInt("rtp.max-radius", 2500));
        int attempts = Math.max(1, getConfig().getInt("rtp.attempts", 20));
        for (int i = 0; i < attempts; i++) {
            int x = ThreadLocalRandom.current().nextInt(-max, max + 1);
            int z = ThreadLocalRandom.current().nextInt(-max, max + 1);
            if (Math.sqrt((double)x*x + (double)z*z) < min) continue;
            int y = world.getHighestBlockYAt(x, z) + 1;
            Location loc = new Location(world, x + 0.5, y, z + 0.5);
            Material floor = world.getBlockAt(x, y - 1, z).getType();
            Material feet = world.getBlockAt(x, y, z).getType();
            Material head = world.getBlockAt(x, y + 1, z).getType();
            if (floor.isSolid() && !feet.isSolid() && !head.isSolid() && !floor.name().contains("LAVA")) {
                p.teleportAsync(loc);
                p.sendMessage(msg("rtp-success"));
                return true;
            }
        }
        p.sendMessage(msg("rtp-failed"));
        return true;
    }
    @Override public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        String cmd = command.getName().toLowerCase();
        if (cmd.equals("nox")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("Players only."); return true; }
            if (args.length > 0 && args[0].equalsIgnoreCase("setlobby")) {
                if (!sender.hasPermission("nox.admin")) { sender.sendMessage(msg("no-permission")); return true; }
                getConfig().set("lobby-world", p.getWorld().getName());
                saveConfig();
                p.sendMessage(color("&aLobby world saved as &e" + p.getWorld().getName()));
                return true;
            }
            if (args.length > 0 && args[0].equalsIgnoreCase("reload")) {
                if (!sender.hasPermission("nox.admin")) { sender.sendMessage(msg("no-permission")); return true; }
                reloadConfig(); p.sendMessage(color("&aNOXCore config reloaded.")); return true;
            }
            openMenu(p); return true;
        }
        if (cmd.equals("lobby")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("Players only."); return true; }
            String lobby = getConfig().getString("lobby-world", "lobby");
            World world = Bukkit.getWorld(lobby);
            if (world == null) { p.sendMessage(msg("lobby-missing")); return true; }
            p.teleportAsync(world.getSpawnLocation()); return true;
        }
        if (cmd.equals("rtp")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("Players only."); return true; }
            if (!p.hasPermission("nox.rtp")) { p.sendMessage(msg("no-permission")); return true; }
            return randomTeleport(p);
        }
        return false;
    }
}