package net.noxcraft.core;

import java.util.*;
import net.milkbowl.vault.economy.Economy;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.RegisteredServiceProvider;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.attribute.Attribute;
import org.bukkit.BanList;
import org.bukkit.configuration.file.YamlConfiguration;
import java.io.File;
import java.lang.reflect.Method;

public final class NOXcraftCore extends JavaPlugin implements Listener, CommandExecutor {
    private static final String PREFIX="§8[§5NOXcraft§8] §r";
    private static final String MENU="§5NOXcraft §8» §dWorlds";
    private static final String SHOP="§5NOXcraft §8» §6Player Shop";
    private static final String ADMIN_SHOP="§4NOXcraft §8» §cAdmin Shop";
    private final Map<Integer,String> menuTargets=new HashMap<>();
    private final Map<Integer,ShopItem> shopItems=new HashMap<>();
    private Economy economy;
    private File rulesFile;
    private YamlConfiguration rulesData;
    private static final int RULES_VERSION = 1;
    private static final String RULES_MENU = "§5NOXcraft §8» §eServer Rules";
    private static final String DISCORD_INVITE = "https://discord.gg/jPTt7zrmxk";
    private String activeEvent = "";

    private record ShopItem(Material material,double price) {}

    @Override public void onEnable() {
        saveDefaultConfig();
        for(String cmd: List.of("nox","sethome","home","delhome","homes","shop","adminshop","eco","noxban","noxevent","rules")) {
            PluginCommand c=getCommand(cmd);
            if(c!=null)c.setExecutor(this);
        }
        getServer().getPluginManager().registerEvents(this,this);
        rulesFile = new File(getDataFolder(), "rules.yml");
        if (!rulesFile.exists()) { getDataFolder().mkdirs(); try { rulesFile.createNewFile(); } catch (Exception ex) { getLogger().severe("Could not create rules.yml: " + ex.getMessage()); } }
        rulesData = YamlConfiguration.loadConfiguration(rulesFile);
        setupEconomy();
        getLogger().info("NOXcraftCore enabled. Vault economy: "+(economy!=null));
    }

    private void setupEconomy() {
        RegisteredServiceProvider<Economy> rsp=getServer().getServicesManager().getRegistration(Economy.class);
        if(rsp!=null)economy=rsp.getProvider();
    }

    @Override public boolean onCommand(CommandSender s,Command c,String label,String[] a) {
        String cmd=c.getName().toLowerCase(Locale.ROOT);

        if(cmd.equals("rules")) { if(s instanceof Player p) openRules(p); return true; }
        if(cmd.equals("noxban")) {
            if(!s.hasPermission("noxcraft.ban")) return deny(s);
            if(a.length < 2) { s.sendMessage(PREFIX+"§c/noxban <player> <reason>"); return true; }
            String targetName=a[0], reason=String.join(" ",Arrays.copyOfRange(a,1,a.length));
            Bukkit.getBanList(BanList.Type.NAME).addBan(targetName, reason, null, s.getName());
            Player target=Bukkit.getPlayerExact(targetName);
            if(target!=null) target.kickPlayer("§cYou are banned from NOXcraft.\n§7Reason: §f"+reason+"\n\n§eAppeal: join Discord and open a ticket:\n§b"+DISCORD_INVITE);
            Bukkit.broadcastMessage(PREFIX+"§c"+targetName+" §7was banned. §cReason: §f"+reason);
            for(Player staff:Bukkit.getOnlinePlayers()) if(staff.hasPermission("noxcraft.ban")) staff.sendMessage(PREFIX+"§eBan recorded by "+s.getName()+": "+targetName+" — "+reason);
            s.sendMessage(PREFIX+"§aBan applied. The ban message includes the reason and Discord appeal link."); return true;
        }
        if(cmd.equals("noxevent")) {
            if(a.length==0) { s.sendMessage(PREFIX+"§e/noxevent setspawn | start <name> | join | stop | info"); return true; }
            if(a[0].equalsIgnoreCase("setspawn") && s instanceof Player p && p.hasPermission("noxcraft.event.admin")) { getConfig().set("events.spawn",p.getLocation()); saveConfig(); p.sendMessage(PREFIX+"§aEvent spawn saved."); return true; }
            if(a[0].equalsIgnoreCase("start") && s.hasPermission("noxcraft.event.admin") && a.length>=2) { activeEvent=String.join(" ",Arrays.copyOfRange(a,1,a.length)); Bukkit.broadcastMessage(PREFIX+"§dEvent started: §f"+activeEvent+" §7Use §e/noxevent join"); return true; }
            if(a[0].equalsIgnoreCase("stop") && s.hasPermission("noxcraft.event.admin")) { if(activeEvent.isBlank()) { s.sendMessage(PREFIX+"§cNo active event."); return true; } Bukkit.broadcastMessage(PREFIX+"§cEvent ended: §f"+activeEvent); activeEvent=""; return true; }
            if(a[0].equalsIgnoreCase("join") && s instanceof Player p) { if(activeEvent.isBlank()) { p.sendMessage(PREFIX+"§cThere is no active event."); return true; } Location loc=getConfig().getLocation("events.spawn"); if(loc==null || loc.getWorld()==null) { p.sendMessage(PREFIX+"§cEvent spawn is not configured. Ask staff."); return true; } p.teleportAsync(loc); p.sendMessage(PREFIX+"§aJoining event: §f"+activeEvent); return true; }
            if(a[0].equalsIgnoreCase("info")) { s.sendMessage(PREFIX+(activeEvent.isBlank()?"§7No active event.":"§dActive event: §f"+activeEvent)); return true; }
            return deny(s);
        }
        if(cmd.equals("nox")) {
            if(a.length==0||a[0].equalsIgnoreCase("menu")) {
                if(s instanceof Player p)openWorldMenu(p); else s.sendMessage("Players only.");
            } else if(a[0].equalsIgnoreCase("setup")&&s.hasPermission("noxcraft.admin"))setupWorlds(s);
            else if(a[0].equalsIgnoreCase("setspawn")&&s instanceof Player p&&p.hasPermission("noxcraft.admin")) {
                getConfig().set("hub-spawn",p.getLocation());saveConfig();p.sendMessage(PREFIX+"§aHub spawn saved.");
            } else if(a[0].equalsIgnoreCase("rtp")&&s instanceof Player p)randomTeleport(p);
            else s.sendMessage(PREFIX+"§7/nox [menu|setup|setspawn|rtp|info]");
            return true;
        }
        if(cmd.equals("sethome")) {
            if(!(s instanceof Player p))return true;
            int slot=parseSlot(a); if(slot<1||slot>5){p.sendMessage(PREFIX+"§cUse /sethome 1-5");return true;}
            Location loc=p.getLocation();
            if(isInsideOtherHome(p,loc)){p.sendMessage(PREFIX+"§cThis area is protected by another player's home.");return true;}
            String path="homes."+p.getUniqueId()+"."+slot;
            getConfig().set(path+".world",loc.getWorld().getName());
            getConfig().set(path+".x",loc.getX());getConfig().set(path+".y",loc.getY());getConfig().set(path+".z",loc.getZ());
            getConfig().set(path+".yaw",loc.getYaw());getConfig().set(path+".pitch",loc.getPitch());
            saveConfig();p.sendMessage(PREFIX+"§aHome "+slot+" saved and its area is protected.");
            return true;
        }
        if(cmd.equals("home")) {
            if(!(s instanceof Player p))return true;
            int slot=parseSlot(a);if(slot<1||slot>5){p.sendMessage(PREFIX+"§cUse /home 1-5");return true;}
            String path="homes."+p.getUniqueId()+"."+slot;
            if(!getConfig().contains(path+".world")){p.sendMessage(PREFIX+"§cYou have no home in slot "+slot+". Use /sethome "+slot);return true;}
            World w=Bukkit.getWorld(getConfig().getString(path+".world"));
            if(w==null){p.sendMessage(PREFIX+"§cThat home world is unavailable.");return true;}
            Location l=new Location(w,getConfig().getDouble(path+".x"),getConfig().getDouble(path+".y"),getConfig().getDouble(path+".z"),(float)getConfig().getDouble(path+".yaw"),(float)getConfig().getDouble(path+".pitch"));
            p.teleportAsync(l);p.sendMessage(PREFIX+"§aTeleporting to home "+slot+".");return true;
        }
        if(cmd.equals("delhome")) {
            if(!(s instanceof Player p))return true;
            int slot=parseSlot(a);if(slot<1||slot>5){p.sendMessage(PREFIX+"§cUse /delhome 1-5");return true;}
            getConfig().set("homes."+p.getUniqueId()+"."+slot,null);saveConfig();p.sendMessage(PREFIX+"§eHome "+slot+" removed.");return true;
        }
        if(cmd.equals("homes")) {
            if(!(s instanceof Player p))return true;
            StringJoiner j=new StringJoiner(" §8| ");
            for(int i=1;i<=5;i++)j.add("§e"+i+": "+(getConfig().contains("homes."+p.getUniqueId()+"."+i+".world")?"§aSet":"§7Empty"));
            p.sendMessage(PREFIX+j);return true;
        }
        if(cmd.equals("shop")) {if(s instanceof Player p)openShop(p,false);return true;}
        if(cmd.equals("adminshop")) {if(!s.hasPermission("noxcraft.adminshop"))return deny(s);if(s instanceof Player p)openShop(p,true);return true;}
        if(cmd.equals("eco")) {
            if(!s.hasPermission("noxcraft.economy"))return deny(s);
            if(a.length<3){s.sendMessage("§c/eco give|take|set <player> <amount>");return true;}
            Player target=Bukkit.getPlayerExact(a[1]);double amount;
            try{amount=Double.parseDouble(a[2]);}catch(Exception ex){s.sendMessage("§cInvalid amount.");return true;}
            if(target==null||economy==null||amount<0){s.sendMessage("§cPlayer/economy unavailable or invalid amount.");return true;}
            switch(a[0].toLowerCase(Locale.ROOT)){
                case "give" -> economy.depositPlayer(target,amount);
                case "take" -> economy.withdrawPlayer(target,amount);
                case "set" -> {economy.withdrawPlayer(target,economy.getBalance(target));economy.depositPlayer(target,amount);}
                default -> {s.sendMessage("§cUse give, take or set.");return true;}
            }
            s.sendMessage(PREFIX+"§aUpdated "+target.getName()+" balance.");target.sendMessage(PREFIX+"§eYour balance was updated by staff.");return true;
        }
        return false;
    }


    private boolean hasAcceptedRules(Player p) { return rulesData != null && rulesData.getInt("accepted."+p.getUniqueId(),0) == RULES_VERSION; }
    private void saveRulesAcceptance(Player p) {
        rulesData.set("accepted."+p.getUniqueId(),RULES_VERSION);
        try { rulesData.save(rulesFile); } catch(Exception ex) { getLogger().severe("Could not save rules acceptance: "+ex.getMessage()); }
    }
    private boolean authMeReady(Player p) {
        if (!Bukkit.getPluginManager().isPluginEnabled("AuthMe")) return true;
        try {
            Class<?> api=Class.forName("fr.xephi.authme.api.v3.AuthMeApi");
            Object instance=api.getMethod("getInstance").invoke(null);
            Method check=api.getMethod("isAuthenticated",Player.class);
            return Boolean.TRUE.equals(check.invoke(instance,p));
        } catch(Exception ex) { return false; }
    }
    @EventHandler public void onJoinForRules(PlayerJoinEvent e) {
        Player p=e.getPlayer();
        new org.bukkit.scheduler.BukkitRunnable() {
            int attempts=0;
            @Override public void run() {
                if(!p.isOnline()) { cancel(); return; }
                if(authMeReady(p)) { cancel(); if(!hasAcceptedRules(p)) openRules(p); return; }
                if(++attempts>=300) { cancel(); p.kickPlayer("§cPlease complete server registration/login, then reconnect."); }
            }
        }.runTaskTimer(this,40L,20L);
    }
    private void openRules(Player p) {
        Inventory inv=Bukkit.createInventory(null,54,RULES_MENU);
        String[] rules={"احترم كل اللاعبين وممنوع التنمر أو المضايقة.","ممنوع السبام والإعلانات العشوائية.","ممنوع الغش أو استغلال الثغرات.","ممنوع تخريب ممتلكات الآخرين.","التزم بتعليمات الإدارة واعترض بأدب.","ممنوع انتحال شخصية لاعب أو إداري.","ممنوع الروابط الضارة وطلب كلمات المرور.","استخدم العوالم والقنوات المخصصة.","العقوبات حسب المخالفة ويمكن استئنافها.","احمِ حسابك ولا تشارك بيانات الدخول."};
        for(int i=0;i<rules.length;i++) { ItemStack paper=new ItemStack(Material.PAPER); ItemMeta meta=paper.getItemMeta(); meta.setDisplayName("§eالقانون "+(i+1)); meta.setLore(List.of("§7"+rules[i])); paper.setItemMeta(meta); inv.setItem(10+i,paper); }
        ItemStack accept=new ItemStack(Material.LIME_WOOL); ItemMeta am=accept.getItemMeta(); am.setDisplayName("§aأوافق على القوانين"); am.setLore(List.of("§7اضغط للموافقة وحفظها لحسابك.")); accept.setItemMeta(am); inv.setItem(49,accept);
        ItemStack decline=new ItemStack(Material.RED_WOOL); ItemMeta dm=decline.getItemMeta(); dm.setDisplayName("§cمش موافق"); dm.setLore(List.of("§7سيتم إخراجك من السيرفر.")); decline.setItemMeta(dm); inv.setItem(53,decline);
        p.openInventory(inv);
    }
    @EventHandler public void onRulesClick(InventoryClickEvent e) {
        if(!RULES_MENU.equals(e.getView().getTitle())) return; e.setCancelled(true);
        if(!(e.getWhoClicked() instanceof Player p)) return;
        if(e.getRawSlot()==49) { saveRulesAcceptance(p); p.closeInventory(); p.sendMessage(PREFIX+"§aتم حفظ موافقتك. مش هتحتاج توافق تاني إلا لو القوانين اتحدثت."); }
        else if(e.getRawSlot()==53) p.kickPlayer("§cلا يمكنك اللعب بدون الموافقة على قوانين NOXcraft.");
    }
    @EventHandler public void onRulesClose(org.bukkit.event.inventory.InventoryCloseEvent e) {
        if(!RULES_MENU.equals(e.getView().getTitle()) || !(e.getPlayer() instanceof Player p)) return;
        if(!hasAcceptedRules(p) && p.isOnline()) Bukkit.getScheduler().runTaskLater(this,()->{ if(p.isOnline()&&!hasAcceptedRules(p)) openRules(p); },1L);
    }
    @EventHandler public void onRulesMove(PlayerMoveEvent e) {
        if(!hasAcceptedRules(e.getPlayer()) && e.getTo()!=null && (e.getFrom().getX()!=e.getTo().getX() || e.getFrom().getY()!=e.getTo().getY() || e.getFrom().getZ()!=e.getTo().getZ())) e.setTo(e.getFrom());
    }
    @EventHandler public void onRulesChat(AsyncPlayerChatEvent e) { if(!hasAcceptedRules(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onRulesCommand(PlayerCommandPreprocessEvent e) { if(!hasAcceptedRules(e.getPlayer()) && !e.getMessage().toLowerCase(Locale.ROOT).startsWith("/rules")) e.setCancelled(true); }
    @EventHandler public void onRulesInteract(PlayerInteractEvent e) { if(!hasAcceptedRules(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onRulesDrop(PlayerDropItemEvent e) { if(!hasAcceptedRules(e.getPlayer())) e.setCancelled(true); }
    @EventHandler public void onRulesPickup(org.bukkit.event.entity.EntityPickupItemEvent e) { if(e.getEntity() instanceof Player p && !hasAcceptedRules(p)) e.setCancelled(true); }

    private int parseSlot(String[] a){try{return a.length==0?1:Integer.parseInt(a[0]);}catch(Exception e){return -1;}}
    private boolean deny(CommandSender s){s.sendMessage(PREFIX+"§cYou don't have permission.");return true;}

    private boolean isInsideOtherHome(Player p,Location l) {
        for(String owner:getConfig().getConfigurationSection("homes")==null?Set.<String>of():getConfig().getConfigurationSection("homes").getKeys(false)){
            if(owner.equals(p.getUniqueId().toString()))continue;
            var section=getConfig().getConfigurationSection("homes."+owner);if(section==null)continue;
            for(String slot:section.getKeys(false)){
                String path="homes."+owner+"."+slot;
                if(!Objects.equals(l.getWorld().getName(),getConfig().getString(path+".world")))continue;
                double dx=l.getX()-getConfig().getDouble(path+".x"),dz=l.getZ()-getConfig().getDouble(path+".z");
                if(Math.abs(dx)<=8&&Math.abs(dz)<=8&&Math.abs(l.getY()-getConfig().getDouble(path+".y"))<=6)return true;
            }
        }return false;
    }
    private boolean protectedFrom(Player p,Location l) {
        var all=getConfig().getConfigurationSection("homes");if(all==null)return false;
        for(String owner:all.getKeys(false)){
            var section=getConfig().getConfigurationSection("homes."+owner);if(section==null)continue;
            for(String slot:section.getKeys(false)){
                String path="homes."+owner+"."+slot;
                if(!Objects.equals(l.getWorld().getName(),getConfig().getString(path+".world")))continue;
                double dx=l.getX()-getConfig().getDouble(path+".x"),dz=l.getZ()-getConfig().getDouble(path+".z");
                if(Math.abs(dx)<=8&&Math.abs(dz)<=8&&Math.abs(l.getY()-getConfig().getDouble(path+".y"))<=6&&!owner.equals(p.getUniqueId().toString())&&!p.hasPermission("noxcraft.bypass.protection"))return true;
            }
        }return false;
    }
    @EventHandler public void onBreak(BlockBreakEvent e){if(protectedFrom(e.getPlayer(),e.getBlock().getLocation())){e.setCancelled(true);e.getPlayer().sendMessage(PREFIX+"§cThis home is protected.");}}
    @EventHandler public void onPlace(BlockPlaceEvent e){if(protectedFrom(e.getPlayer(),e.getBlock().getLocation())){e.setCancelled(true);e.getPlayer().sendMessage(PREFIX+"§cThis home is protected.");}}
    @EventHandler public void onInteract(PlayerInteractEvent e){
        if(e.getClickedBlock()!=null&&protectedFrom(e.getPlayer(),e.getClickedBlock().getLocation())){e.setCancelled(true);e.getPlayer().sendMessage(PREFIX+"§cThis home is protected.");}
        if(e.getClickedBlock()!=null&&e.getClickedBlock().getType()==Material.ENDER_CHEST)return;
    }

    private void openShop(Player p,boolean admin){
        Inventory inv=Bukkit.createInventory(null,54,admin?ADMIN_SHOP:SHOP);shopItems.clear();
        Material[] mats={Material.BREAD,Material.COOKED_BEEF,Material.TORCH,Material.OAK_LOG,Material.IRON_INGOT,Material.GOLD_INGOT,Material.DIAMOND,Material.EMERALD,Material.ENDER_PEARL,Material.GOLDEN_APPLE,Material.EXPERIENCE_BOTTLE,Material.OBSIDIAN,Material.SHIELD,Material.BOW,Material.ARROW,Material.ENCHANTED_BOOK};
        double[] prices={5,12,2,8,35,60,250,180,30,120,45,90,150,80,3,200};
        for(int i=0;i<mats.length;i++){ItemStack it=new ItemStack(mats[i],mats[i]==Material.ARROW?16:1);ItemMeta m=it.getItemMeta();m.setDisplayName("§f"+pretty(mats[i]));m.setLore(List.of(admin?"§aFREE • Admin access":"§6Price: §e"+prices[i]+" coins","§7Click to purchase"));it.setItemMeta(m);inv.setItem(i,it);shopItems.put(i,new ShopItem(mats[i],prices[i]));}
        p.openInventory(inv);
    }
    private String pretty(Material m){String s=m.name().toLowerCase(Locale.ROOT).replace('_',' ');return Character.toUpperCase(s.charAt(0))+s.substring(1);}
    @EventHandler public void onShopClick(InventoryClickEvent e){
        if(!(e.getWhoClicked() instanceof Player p))return;
        String title=e.getView().getTitle();boolean admin=ADMIN_SHOP.equals(title);
        if(!admin&&!SHOP.equals(title))return;e.setCancelled(true);
        ShopItem item=shopItems.get(e.getRawSlot());if(item==null)return;
        if(!admin&&(economy==null||economy.getBalance(p)<item.price())){p.sendMessage(PREFIX+"§cNot enough coins, or economy is not installed.");return;}
        if(!admin)economy.withdrawPlayer(p,item.price());
        Map<Integer,ItemStack> leftover=p.getInventory().addItem(new ItemStack(item.material(),item.material()==Material.ARROW?16:1));
        leftover.values().forEach(it->p.getWorld().dropItemNaturally(p.getLocation(),it));
        p.sendMessage(PREFIX+(admin?"§aAdmin purchase: free.":"§aPurchase complete."));
    }

    private void openWorldMenu(Player p){
        Inventory inv=Bukkit.createInventory(null,27,MENU);menuTargets.clear();
        add(inv,11,Material.GRASS_BLOCK,"§aSMP","§7Survival world","smp");
        add(inv,12,Material.FEATHER,"§bParkour","§7Jump course","parkour");
        add(inv,13,Material.BRICKS,"§eBuild Battle","§7Creative plots","buildbattle");
        add(inv,14,Material.HEART_OF_THE_SEA,"§cLifesteal","§7Heart challenge","lifesteal");
        add(inv,15,Material.ENDER_PEARL,"§dRTP Zone","§7Random safe teleport","rtp");
        add(inv,16,Material.FIREWORK_ROCKET,"§6Events","§7Join active server events","events");
        add(inv,22,Material.COMPASS,"§fLobby","§7Return to spawn","hub");p.openInventory(inv);
    }
    private void add(Inventory inv,int slot,Material mat,String name,String lore,String target){
        ItemStack it=new ItemStack(mat);ItemMeta m=it.getItemMeta();m.setDisplayName(name);m.setLore(List.of(lore,"§8Click to travel"));it.setItemMeta(m);inv.setItem(slot,it);menuTargets.put(slot,target);
    }
    @EventHandler public void onMenuClick(InventoryClickEvent e){
        if(!(e.getWhoClicked() instanceof Player p)||!MENU.equals(e.getView().getTitle()))return;e.setCancelled(true);
        String target=menuTargets.get(e.getRawSlot());if(target==null)return;p.closeInventory();
        if(target.equals("rtp")){randomTeleport(p);return;}
        World w=Bukkit.getWorld(getConfig().getString("worlds."+target,"nox_"+target));
        if(w==null){p.sendMessage(PREFIX+"§cWorld missing. Run /nox setup.");return;}p.teleportAsync(w.getSpawnLocation());
    }

    private void setupWorlds(CommandSender s){
        for(String key:new String[]{"hub","smp","parkour","buildbattle","lifesteal","rtp","events"}){
            String name=getConfig().getString("worlds."+key,"nox_"+key);World w=Bukkit.getWorld(name);
            if(w==null)w=Bukkit.createWorld(new WorldCreator(name));if(w==null)continue;
            w.setAutoSave(true);
            if(key.equals("hub")){platform(w,-14,14,-14,14,100,Material.DEEPSLATE_TILES);platform(w,-5,5,-5,5,101,Material.POLISHED_BLACKSTONE);w.getBlockAt(0,102,0).setType(Material.BEACON);w.setSpawnLocation(0,103,0);spawnSelectorNPCs(w);}
            if(key.equals("parkour")){int x=0,z=0,y=100;Material[] ms={Material.LIME_CONCRETE,Material.CYAN_CONCRETE,Material.PURPLE_CONCRETE,Material.YELLOW_CONCRETE};for(int i=0;i<30;i++){x+=(i%2==0?3:-2);z+=3;y+=i%4==0?1:0;platform(w,x,x+1,z,z+1,y,ms[i%ms.length]);}w.setSpawnLocation(0,101,0);}
            if(key.equals("buildbattle")){for(int i=0;i<8;i++){int px=(i%4)*28-42,pz=(i/4)*32-16;platform(w,px,px+20,pz,pz+20,90,Material.WHITE_CONCRETE);}w.setSpawnLocation(0,92,0);}
            if(key.equals("lifesteal")){platform(w,-24,24,-24,24,90,Material.POLISHED_DEEPSLATE);w.setSpawnLocation(0,92,0);}
            if(key.equals("events")){platform(w,-32,32,-32,32,90,Material.SMOOTH_QUARTZ);w.setSpawnLocation(0,92,0);}
            if(key.equals("rtp"))w.getWorldBorder().setSize(5000);
        }s.sendMessage(PREFIX+"§aWorlds created/checked. Protect the lobby with WorldGuard before public opening.");
    }
    private void platform(World w,int x1,int x2,int z1,int z2,int y,Material m){for(int x=x1;x<=x2;x++)for(int z=z1;z<=z2;z++)w.getBlockAt(x,y,z).setType(m,false);}
    private void spawnSelectorNPCs(World w){
        Location base=w.getSpawnLocation().clone().add(0,0,5);
        String[] labels={"SMP","Parkour","Build Battle","Lifesteal","RTP","Events"};
        for(int i=0;i<labels.length;i++){
            String label=labels[i];
            Location at=base.clone().add((i-2)*2.5,0,0);
            boolean exists=w.getNearbyEntities(at,1.2,2.0,1.2).stream()
                .anyMatch(e->e instanceof Villager v&&v.getCustomName()!=null&&v.getCustomName().equals("§5[NOX] "+label));
            if(exists)continue;
            Villager npc=w.spawn(at,Villager.class);
            npc.setAI(false);npc.setInvulnerable(true);npc.setSilent(true);
            npc.setCollidable(false);npc.setCustomName("§5[NOX] "+label);
            npc.setCustomNameVisible(true);npc.setRemoveWhenFarAway(false);
        }
    }
    @EventHandler public void onSelectorNpc(PlayerInteractEntityEvent e){
        if(!(e.getRightClicked() instanceof Villager v)||v.getCustomName()==null||!v.getCustomName().startsWith("§5[NOX] "))return;
        e.setCancelled(true);
        String key=v.getCustomName().substring("§5[NOX] ".length()).toLowerCase(Locale.ROOT).replace(" ","");
        Player p=e.getPlayer();
        if(key.equals("rtp")){randomTeleport(p);return;}
        World target=Bukkit.getWorld(getConfig().getString("worlds."+key,"nox_"+key));
        if(target==null){p.sendMessage(PREFIX+"§cWorld not ready. Ask staff to run /nox setup.");return;}
        p.teleportAsync(target.getSpawnLocation());
        p.sendMessage(PREFIX+"§aTraveling to "+key+".");
    }

    private void randomTeleport(Player p){
        World w=Bukkit.getWorld(getConfig().getString("settings.rtp-world","nox_rtp"));if(w==null){p.sendMessage(PREFIX+"§cRTP world not ready.");return;}
        int min=getConfig().getInt("settings.rtp-min-radius",150),max=getConfig().getInt("settings.rtp-max-radius",1800);
        Random r=new Random();for(int i=0;i<30;i++){int x=(r.nextBoolean()?1:-1)*(min+r.nextInt(max-min+1)),z=(r.nextBoolean()?1:-1)*(min+r.nextInt(max-min+1));int y=w.getHighestBlockYAt(x,z);Block floor=w.getBlockAt(x,y-1,z);
            if(y<60||y>125||!floor.getType().isSolid()||floor.isLiquid()||w.getBlockAt(x,y,z).isLiquid())continue;
            p.teleportAsync(new Location(w,x+.5,y+1,z+.5));return;}p.sendMessage(PREFIX+"§cNo safe RTP spot found. Try again.");
    }
    @EventHandler public void onDeath(PlayerDeathEvent e){
        Player victim=e.getEntity();if(!victim.getWorld().getName().equalsIgnoreCase(getConfig().getString("worlds.lifesteal","nox_lifesteal")))return;
        Player killer=victim.getKiller();if(killer==null)return;
        var va=victim.getAttribute(Attribute.GENERIC_MAX_HEALTH);var ka=killer.getAttribute(Attribute.GENERIC_MAX_HEALTH);if(va==null||ka==null)return;
        va.setBaseValue(Math.max(2,va.getBaseValue()-2));ka.setBaseValue(Math.min(40,ka.getBaseValue()+2));
        killer.sendMessage(PREFIX+"§aYou gained a heart.");victim.sendMessage(PREFIX+"§cYou lost a heart.");
    }
}
