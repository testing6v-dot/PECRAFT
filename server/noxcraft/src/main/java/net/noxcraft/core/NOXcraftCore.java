package net.noxcraft.core;

import java.util.*;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.java.JavaPlugin;

public final class NOXcraftCore extends JavaPlugin implements Listener, CommandExecutor {
    private final Map<Integer, String> menuTargets = new HashMap<>();
    private static final String MENU_TITLE = ChatColor.DARK_PURPLE + "NOXcraft " + ChatColor.GRAY + "» " + ChatColor.LIGHT_PURPLE + "Worlds";
    private static final String NPC_PREFIX = "§5[NOX] ";

    @Override public void onEnable() {
        saveDefaultConfig();
        Objects.requireNonNull(getCommand("nox")).setExecutor(this);
        getServer().getPluginManager().registerEvents(this, this);
        getServer().getScheduler().runTaskTimer(this, this::refreshBoards, 20L, 100L);
        getLogger().info("NOXcraftCore enabled. Run /nox setup once to generate starter worlds.");
    }

    @Override public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (args.length == 0 || args[0].equalsIgnoreCase("menu")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("This command is for players."); return true; }
            openMenu(p); return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        if (sub.equals("info")) {
            sender.sendMessage(color("&8[&5NOXcraft&8] &fCore &a1.0.0 &7| Hub menu, NPC selector, worlds, RTP and Lifesteal hearts"));
            return true;
        }
        if (sub.equals("setup")) {
            if (!sender.hasPermission("noxcraft.admin")) return deny(sender);
            setupWorlds(sender); return true;
        }
        if (sub.equals("setspawn")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("Run this in-game."); return true; }
            if (!p.hasPermission("noxcraft.admin")) return deny(sender);
            getConfig().set("hub-spawn.world", p.getWorld().getName());
            getConfig().set("hub-spawn.x", p.getLocation().getX());
            getConfig().set("hub-spawn.y", p.getLocation().getY());
            getConfig().set("hub-spawn.z", p.getLocation().getZ());
            getConfig().set("hub-spawn.yaw", p.getLocation().getYaw());
            getConfig().set("hub-spawn.pitch", p.getLocation().getPitch());
            saveConfig(); p.sendMessage(color("&aNOXcraft hub spawn saved.")); return true;
        }
        if (sub.equals("rtp")) {
            if (!(sender instanceof Player p)) { sender.sendMessage("Run this in-game."); return true; }
            if (!p.hasPermission("noxcraft.play")) return deny(sender);
            randomTeleport(p); return true;
        }
        sender.sendMessage(color("&cUsage: /nox [menu|setup|setspawn|rtp|info]"));
        return true;
    }

    private void setupWorlds(CommandSender sender) {
        String[] keys = {"hub","smp","parkour","buildbattle","lifesteal","rtp"};
        for (String key : keys) {
            String name = getConfig().getString("worlds." + key, "nox_" + key);
            World world = Bukkit.getWorld(name);
            if (world == null) world = Bukkit.createWorld(new WorldCreator(name));
            if (world == null) { sender.sendMessage(color("&cCould not create world: " + name)); continue; }
            world.setAutoSave(true);
            if (key.equals("hub")) { buildHub(world); spawnSelectorNPCs(world); }
            if (key.equals("parkour")) buildParkour(world);
            if (key.equals("buildbattle")) buildBuildBattle(world);
            if (key.equals("lifesteal")) buildArena(world);
            if (key.equals("rtp")) world.getWorldBorder().setSize(5000);
        }
        sender.sendMessage(color("&aNOXcraft starter worlds created/checked. &7Generated layouts are starter builds; customize and protect them before public launch."));
    }

    private void buildHub(World w) {
        int y = Math.max(w.getHighestBlockYAt(0,0) + 8, 100);
        platform(w, -12, 12, -12, 12, y, Material.DEEPSLATE_TILES);
        platform(w, -5, 5, -5, 5, y + 1, Material.POLISHED_BLACKSTONE);
        w.getBlockAt(0,y+2,0).setType(Material.BEACON);
        for (int x=-10; x<=10; x+=5) for (int z=-10; z<=10; z+=5)
            if (Math.abs(x)==10 || Math.abs(z)==10) w.getBlockAt(x,y+1,z).setType(Material.SEA_LANTERN);
        w.setSpawnLocation(0,y+2,0);
    }
    private void spawnSelectorNPCs(World w) {
        Location base=w.getSpawnLocation().clone().add(0,0,4);
        String[] labels={"SMP","Parkour","Build Battle","Lifesteal","RTP"};
        for(int i=0;i<labels.length;i++) {
            final String label=labels[i];
            boolean exists=w.getNearbyEntities(base.clone().add(i*2-4,0,0),1.2,2,1.2).stream()
                .anyMatch(e -> e instanceof Villager v && v.getCustomName()!=null && v.getCustomName().equals(NPC_PREFIX+label));
            if(exists) continue;
            Villager npc=w.spawn(base.clone().add(i*2-4,0,0),Villager.class);
            npc.setAI(false); npc.setInvulnerable(true); npc.setSilent(true); npc.setCollidable(false);
            npc.setCustomName(NPC_PREFIX+label); npc.setCustomNameVisible(true); npc.setRemoveWhenFarAway(false);
        }
    }
    @EventHandler public void onSelectorNpc(PlayerInteractEntityEvent e) {
        if(!(e.getRightClicked() instanceof Villager v) || v.getCustomName()==null || !v.getCustomName().startsWith(NPC_PREFIX)) return;
        e.setCancelled(true);
        String key=v.getCustomName().substring(NPC_PREFIX.length()).toLowerCase(Locale.ROOT).replace(' ','');
        Player p=e.getPlayer();
        if(key.equals("rtp")) { randomTeleport(p); return; }
        if(key.equals("buildbattle")) key="buildbattle";
        String wn=getConfig().getString("worlds."+key,"nox_"+key);
        World w=Bukkit.getWorld(wn);
        if(w==null) { p.sendMessage(color("&cWorld not ready. Ask an admin to run /nox setup.")); return; }
        p.teleportAsync(w.getSpawnLocation());
    }
    private void buildParkour(World w) {
        int x=0, y=100, z=0;
        Material[] mats={Material.LIME_CONCRETE,Material.CYAN_CONCRETE,Material.PURPLE_CONCRETE,Material.YELLOW_CONCRETE};
        for (int i=0;i<28;i++) {
            x += (i%2==0 ? 3 : -2); z += 3; y += (i%4==0 ? 1 : 0);
            platform(w,x,x+1,z,z+1,y,mats[i%mats.length]);
        }
        w.setSpawnLocation(0,101,0);
    }
    private void buildBuildBattle(World w) {
        int y=90;
        for (int i=0;i<8;i++) {
            int x=(i%4)*28-42, z=(i/4)*32-16;
            platform(w,x,x+20,z,z+20,y,Material.WHITE_CONCRETE);
            for(int n=0;n<=20;n+=2) {
                w.getBlockAt(x+n,y+1,z).setType(Material.LIGHT_GRAY_CONCRETE);
                w.getBlockAt(x,y+1,z+n).setType(Material.LIGHT_GRAY_CONCRETE);
            }
        }
        w.setSpawnLocation(0, y+2, -28);
    }
    private void buildArena(World w) {
        int y=90; platform(w,-24,24,-24,24,y,Material.POLISHED_DEEPSLATE);
        for(int x=-24;x<=24;x++) for(int z=-24;z<=24;z++)
            if(Math.abs(x)==24 || Math.abs(z)==24) w.getBlockAt(x,y+1,z).setType(Material.IRON_BARS);
        w.setSpawnLocation(0,y+2,0);
    }
    private void platform(World w,int x1,int x2,int z1,int z2,int y,Material m) {
        for(int x=Math.min(x1,x2);x<=Math.max(x1,x2);x++)
            for(int z=Math.min(z1,z2);z<=Math.max(z1,z2);z++) w.getBlockAt(x,y,z).setType(m,false);
    }

    private void openMenu(Player p) {
        Inventory inv=Bukkit.createInventory(null,27,MENU_TITLE);
        menuTargets.clear();
        add(inv,11,Material.GRASS_BLOCK,"&aSMP Survival","&7Main survival world","smp");
        add(inv,12,Material.FEATHER,"&bParkour","&7Jump course","parkour");
        add(inv,13,Material.BRICKS,"&eBuild Battle","&7Creative build plots","buildbattle");
        add(inv,14,Material.HEART_OF_THE_SEA,"&cLifesteal","&7Heart challenge world","lifesteal");
        add(inv,15,Material.ENDER_PEARL,"&dRTP Zone","&7Random safe teleport","rtp");
        add(inv,22,Material.COMPASS,"&fHub","&7Return to the lobby","hub");
        p.openInventory(inv);
    }
    private void add(Inventory inv,int slot,Material mat,String name,String lore,String target) {
        ItemStack item=new ItemStack(mat); ItemMeta meta=item.getItemMeta();
        meta.setDisplayName(color(name)); meta.setLore(List.of(color(lore),"",color("&8Click to travel")));
        item.setItemMeta(meta); inv.setItem(slot,item); menuTargets.put(slot,target);
    }
    @EventHandler public void onMenuClick(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player p) || !MENU_TITLE.equals(e.getView().getTitle())) return;
        e.setCancelled(true);
        String target=menuTargets.get(e.getRawSlot()); if(target==null) return;
        p.closeInventory();
        if(target.equals("rtp")) { randomTeleport(p); return; }
        String worldName=getConfig().getString("worlds."+target,"nox_"+target);
        World w=Bukkit.getWorld(worldName);
        if(w==null) { p.sendMessage(color("&cWorld not found. Ask an admin to run /nox setup.")); return; }
        p.teleportAsync(w.getSpawnLocation()).thenAccept(ok -> {
            if(ok && p.isOnline()) p.sendMessage(color("&aTeleported to &f"+target+"&a."));
        });
    }
    private void randomTeleport(Player p) {
        String wn=getConfig().getString("settings.rtp-world","nox_rtp");
        World w=Bukkit.getWorld(wn);
        if(w==null) { p.sendMessage(color("&cRTP world is not ready. Ask an admin to run /nox setup.")); return; }
        int min=getConfig().getInt("settings.rtp-min-radius",150), max=getConfig().getInt("settings.rtp-max-radius",1800);
        int attempts=getConfig().getInt("settings.rtp-attempts",24);
        Random random=new Random();
        for(int i=0;i<attempts;i++) {
            int x=random.nextInt(max-min+1)+min; int z=random.nextInt(max-min+1)+min;
            if(random.nextBoolean()) x=-x; if(random.nextBoolean()) z=-z;
            int y=w.getHighestBlockYAt(x,z); Block floor=w.getBlockAt(x,y-1,z);
            if(y<getConfig().getInt("settings.rtp-min-y",60) || y>getConfig().getInt("settings.rtp-max-y",120)) continue;
            if(!floor.getType().isSolid() || floor.isLiquid() || w.getBlockAt(x,y,z).isLiquid()) continue;
            Location loc=new Location(w,x+0.5,y+1,z+0.5);
            p.teleportAsync(loc).thenAccept(ok -> { if(ok && p.isOnline()) p.sendMessage(color("&aRandom teleport complete.")); });
            return;
        }
        p.sendMessage(color("&cCouldn't find a safe location. Try again."));
    }

    @EventHandler public void onLifestealDeath(PlayerDeathEvent e) {
        Player victim=e.getEntity();
        if(!victim.getWorld().getName().equalsIgnoreCase(getConfig().getString("worlds.lifesteal","nox_lifesteal"))) return;
        Player killer=victim.getKiller();
        if(killer==null) return;
        double victimMax=maxHealth(victim), killerMax=maxHealth(killer);
        setMaxHealth(victim,Math.max(2.0,victimMax-2.0));
        setMaxHealth(killer,Math.min(40.0,killerMax+2.0));
        killer.sendMessage(color("&a+1 heart for winning the Lifesteal fight."));
        victim.sendMessage(color("&cYou lost one heart. Your heart count is limited to half a heart minimum."));
    }
    private double maxHealth(Player p) { return Objects.requireNonNull(p.getAttribute(Attribute.MAX_HEALTH)).getBaseValue(); }
    private void setMaxHealth(Player p,double value) {
        var attr=p.getAttribute(Attribute.MAX_HEALTH); if(attr==null) return;
        attr.setBaseValue(value); if(p.getHealth()>value) p.setHealth(value);
    }
    private void refreshBoards() {
        for(Player p:Bukkit.getOnlinePlayers()) {
            Scoreboard board=Bukkit.getScoreboardManager().getNewScoreboard();
            Objective obj=board.registerNewObjective("nox","dummy",color("&5&lNOXCRAFT"));
            obj.setDisplaySlot(org.bukkit.scoreboard.DisplaySlot.SIDEBAR);
            String[] lines={"&7Player: &f"+p.getName(),"&7Rank: &fUse LuckPerms/TAB","&7Online: &a"+Bukkit.getOnlinePlayers().size(),"&7World: &d"+p.getWorld().getName(),"&8noxcraft"};
            int score=lines.length;
            for(String line:lines) obj.getScore(color(line)).setScore(score--);
            p.setScoreboard(board);
        }
    }
    private boolean deny(CommandSender s) { s.sendMessage(color("&cYou don't have permission.")); return true; }
    private String color(String s) { return ChatColor.translateAlternateColorCodes('&',s); }
}
