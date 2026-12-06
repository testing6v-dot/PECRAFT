import os
import sqlite3
import logging
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")
TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = int(os.getenv("GUILD_ID", "0") or 0)
SERVER_INVITE = os.getenv("SERVER_INVITE", "https://discord.gg/jPTt7zrmxk").strip()
RULES_VERSION = "1"
DB_PATH = BASE / "noxcraft_discord.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("noxcraft")

OWNER_USER_ID = 1418290276127997992

# Ordered from highest to lowest. Coordinated dark-gold / jewel palette.
RANKS = [
    ("Owner", 0xF1C75B), ("Co-Owner", 0xC6A0F6), ("Manager", 0x9B8AFB),
    ("Admin", 0xF06A8B), ("Moderator", 0x55A8E8), ("Helper", 0x55C7B0),
    ("Media", 0xE58AD6), ("VIP", 0xE8C66A), ("Player", 0xA7B2C4),
]
STAFF_ROLES = {"Owner", "Co-Owner", "Manager", "Admin", "Moderator", "Helper"}

def rank_permissions(name: str) -> discord.Permissions:
    # No Administrator permission is granted.
    presets = {
        "Owner": dict(manage_guild=True, manage_roles=True, manage_channels=True,
                      kick_members=True, ban_members=True, moderate_members=True,
                      manage_messages=True, manage_nicknames=True, manage_events=True,
                      view_audit_log=True, manage_webhooks=True, manage_threads=True,
                      mention_everyone=True, manage_emojis_and_stickers=True),
        "Co-Owner": dict(manage_roles=True, manage_channels=True, kick_members=True,
                         ban_members=True, moderate_members=True, manage_messages=True,
                         manage_nicknames=True, manage_events=True, view_audit_log=True),
        "Manager": dict(manage_channels=True, kick_members=True, moderate_members=True,
                        manage_messages=True, manage_events=True, view_audit_log=True),
        "Admin": dict(kick_members=True, ban_members=True, moderate_members=True,
                      manage_messages=True, manage_nicknames=True, view_audit_log=True),
        "Moderator": dict(kick_members=True, moderate_members=True, manage_messages=True),
        "Helper": dict(manage_messages=True),
        "Media": dict(attach_files=True, embed_links=True),
        "VIP": dict(use_external_emojis=True),
        "Player": dict(send_messages=True, read_message_history=True, connect=True, speak=True),
    }
    return discord.Permissions(**presets.get(name, {}))

LAYOUT = {
    "✦・📌 START-HERE": [
        ("👋・welcome", "Welcome to the NOXcraft community"),
        ("📜・rules", "Read the rules and accept to unlock the server"),
        ("📢・announcements", "Official server announcements"),
        ("🎭・get-roles", "Choose your community roles"),
    ],
    "💬・COMMUNITY": [
        ("💬・general-chat", "Chat with the community"),
        ("🤝・introductions", "Introduce yourself to everyone"),
        ("🏢・companies", "Company hub and community projects"),
        ("📸・media", "Share screenshots, clips and achievements"),
        ("🤖・bot-commands", "Bot commands and help"),
    ],
    "🎮・GAMES & EVENTS": [
        ("🧭・minecraft", "Minecraft news, updates and worlds"),
        ("🎉・events", "Events, tournaments and community activities"),
        ("🏆・leaderboards", "Scores, rankings and leaderboards"),
        ("💡・suggestions", "Share ideas to improve NOXcraft"),
    ],
    "🏢・COMPANIES": [
        ("🏢・company-directory", "Browse registered community companies"),
        ("📝・company-applications", "Apply to create a community company"),
        ("📣・company-news", "Company announcements and updates"),
        ("🤝・company-partnerships", "Partnerships and collaborations"),
        ("💼・company-chat", "Private company-owner discussions"),
    ],
    "🏦・BANK & ECONOMY": [
        ("🏦・bank-info", "In-game bank information and economy updates"),
        ("💳・bank-support", "In-game bank support and questions"),
        ("📊・market-prices", "Market prices and trading updates"),
        ("🛒・trading", "Player-to-player trading"),
    ],
    "🎫・SUPPORT CENTER": [
        ("🎫・open-a-ticket", "Open a private support ticket"),
        ("⚖️・ban-appeals", "Ban appeal information and requests"),
        ("🐛・bug-reports", "Report bugs and technical issues"),
        ("💡・staff-requests", "Contact the staff team"),
    ],
    "📚・GUIDES & INFO": [
        ("📖・server-guide", "Server guide and getting started"),
        ("🧭・worlds-guide", "Worlds and navigation guide"),
        ("💰・economy-guide", "Economy, shops and trading guide"),
        ("🛡️・security-guide", "Account safety and security tips"),
        ("❓・faq", "Frequently asked questions"),
    ],
    "🎨・CREATORS": [
        ("🎬・content-creators", "Content creators and community media"),
        ("📷・screenshots", "Share your best in-game screenshots"),
        ("🎨・fan-art", "Community artwork and designs"),
    ],
    "🔊・VOICE LOUNGE": [
        ("🔊・General Voice", None),
        ("🎮・Gaming Room 1", None),
        ("🎮・Gaming Room 2", None),
        ("🎵・Music Lounge", None),
        ("🏢・Company Meeting", None),
        ("🎉・Event Stage", None),
        ("🔒・Staff Voice", None),
    ],
    "🛡️・STAFF HQ": [
        ("📋・staff-chat", "Private staff discussion"),
        ("🚨・mod-alerts", "Moderation alerts"),
        ("🧾・ban-logs", "Moderation and ban logs"),
        ("🗂️・staff-notes", "Private staff notes"),
    ],
}

RULES = [
    "احترم جميع الأعضاء والإدارة، وممنوع السب أو التنمر أو التحرش.",
    "ممنوع الغش أو استغلال الثغرات أو استخدام برامج تمنح أفضلية غير عادلة.",
    "ممنوع التخريب والسرقة والإزعاج المتعمد داخل العوالم.",
    "ممنوع الإعلانات والروابط المزعجة أو نشر بيانات شخصية.",
    "التزم بتعليمات المشرفين، واستخدم التذاكر للاعتراض أو طلب المساعدة.",
    "لا تفتح تذاكر كاذبة أو متكررة، ولا تنتحل شخصية أي لاعب أو إداري.",
]

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS accepted (guild_id INTEGER, user_id INTEGER, version TEXT, PRIMARY KEY(guild_id,user_id))")
    con.execute("CREATE TABLE IF NOT EXISTS tickets (guild_id INTEGER, user_id INTEGER, channel_id INTEGER, kind TEXT, PRIMARY KEY(guild_id,user_id,kind))")
    con.commit()
    return con

def is_staff(member: discord.Member) -> bool:
    return member.guild_permissions.administrator or any(r.name in STAFF_ROLES for r in member.roles)

def rules_embed():
    e = discord.Embed(
        title="📜 NOXCRAFT • COMMUNITY RULES",
        description="Read the rules below, then click **Accept Rules** to unlock the community.",
        color=0xD4AF37,
    )
    e.add_field(name="القوانين", value="\n".join(f"**{i}.** {rule}" for i, rule in enumerate(RULES, 1)), inline=False)
    e.set_footer(text=f"NOXcraft • Rules v{RULES_VERSION}")
    return e

class RulesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Accept Rules", style=discord.ButtonStyle.success, emoji="✅", custom_id="nox:rules:accept")
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild or not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message("استخدم الزر داخل سيرفر NOXcraft.", ephemeral=True)
        role = discord.utils.get(interaction.guild.roles, name="Player")
        if role and role not in interaction.user.roles:
            try:
                await interaction.user.add_roles(role, reason="Accepted NOXcraft rules")
            except discord.Forbidden:
                return await interaction.response.send_message("البوت لا يستطيع إعطاء رتبة Player. ارفع رتبة البوت فوق Player.", ephemeral=True)
        with db() as con:
            con.execute("INSERT OR REPLACE INTO accepted VALUES (?,?,?)", (interaction.guild.id, interaction.user.id, RULES_VERSION))
        await interaction.response.send_message("Your acceptance has been saved. Welcome to NOXcraft!", ephemeral=True)

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="nox:rules:decline")
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("You must accept the rules to participate. You will now be removed from the server.", ephemeral=True)
        if isinstance(interaction.user, discord.Member):
            try:
                await interaction.user.kick(reason="Declined NOXcraft rules")
            except discord.Forbidden:
                pass

class AppealView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="فتح تذكرة استئناف", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="nox:appeal:open")
    async def open_appeal(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = bot.get_guild(GUILD_ID)
        if guild is None:
            return await interaction.response.send_message("السيرفر غير متاح حاليًا. جرّب لاحقًا.", ephemeral=True)
        existing = None
        with db() as con:
            row = con.execute("SELECT channel_id FROM tickets WHERE guild_id=? AND user_id=? AND kind='appeal'", (guild.id, interaction.user.id)).fetchone()
            if row:
                existing = guild.get_channel(row[0])
        if existing:
            return await interaction.response.send_message(f"عندك تذكرة مفتوحة بالفعل: {existing.mention}", ephemeral=True)
        category = discord.utils.get(guild.categories, name="🎫・SUPPORT")
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        # Discord يمنع العضو المحظور من رؤية قنوات السيرفر؛ نفك الحظر بعد طلب الاستئناف.
        try:
            await guild.unban(discord.Object(id=interaction.user.id), reason="User requested a ban appeal")
        except discord.NotFound:
            pass
        except discord.Forbidden:
            return await interaction.response.send_message("البوت يحتاج صلاحية Unban Members لفتح الاستئناف.", ephemeral=True)
        user_ref = discord.Object(id=interaction.user.id)
        overwrites[user_ref] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True)
        for role in guild.roles:
            if role.name in STAFF_ROLES:
                overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
        channel = await guild.create_text_channel(
            name=f"appeal-{interaction.user.id}",
            category=category,
            overwrites=overwrites,
            topic=f"Appeal ticket for {interaction.user} ({interaction.user.id})",
            reason="User opened ban appeal",
        )
        with db() as con:
            con.execute("INSERT OR REPLACE INTO tickets VALUES (?,?,?,?)", (guild.id, interaction.user.id, channel.id, "appeal"))
        await channel.send(f"<@{interaction.user.id}> تم فتح طلب الاستئناف. ارجع للسيرفر من الرابط {SERVER_INVITE} ثم اكتب تفاصيل اعتراضك هنا.")
        await interaction.response.send_message(f"تم فك الحظر وفتح قناة الاستئناف. ادخل السيرفر من الرابط {SERVER_INVITE} ثم افتح قناة appeal-{interaction.user.id}.", ephemeral=True)

class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="فتح تذكرة دعم", style=discord.ButtonStyle.success, emoji="🎫", custom_id="nox:ticket:open")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild or not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message("Open a ticket from inside the server.", ephemeral=True)
        with db() as con:
            row = con.execute("SELECT channel_id FROM tickets WHERE guild_id=? AND user_id=? AND kind='support'", (interaction.guild.id, interaction.user.id)).fetchone()
        if row and interaction.guild.get_channel(row[0]):
            return await interaction.response.send_message(f"عندك تذكرة مفتوحة: <#{row[0]}>", ephemeral=True)
        category = discord.utils.get(interaction.guild.categories, name="🎫・SUPPORT")
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True),
        }
        for role in interaction.guild.roles:
            if role.name in STAFF_ROLES:
                overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
        ch = await interaction.guild.create_text_channel(f"ticket-{interaction.user.name[:18]}", category=category, overwrites=overwrites)
        with db() as con:
            con.execute("INSERT OR REPLACE INTO tickets VALUES (?,?,?,?)", (interaction.guild.id, interaction.user.id, ch.id, "support"))
        await ch.send(f"{interaction.user.mention} Describe your request here. The NOXcraft staff team will assist you.")
        await interaction.response.send_message(f"اتفتحت تذكرتك: {ch.mention}", ephemeral=True)

class NOXBot(commands.Bot):
    async def setup_hook(self):
        self.add_view(RulesView())
        self.add_view(AppealView())
        self.add_view(TicketPanelView())
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

intents = discord.Intents.default()
intents.members = True
bot = NOXBot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    log.info("Logged in as %s (%s)", bot.user, bot.user.id)

@bot.event
async def on_member_join(member: discord.Member):
    with db() as con:
        row = con.execute("SELECT version FROM accepted WHERE guild_id=? AND user_id=?", (member.guild.id, member.id)).fetchone()
    if row and row[0] == RULES_VERSION:
        return
    channel = discord.utils.get(member.guild.text_channels, name="👋・welcome")
    if channel:
        await channel.send(f"أهلاً {member.mention}! لازم تقرأ القوانين وتوافق عليها قبل المشاركة.")
    rules_channel = discord.utils.get(member.guild.text_channels, name="📜・rules")
    if rules_channel:
        await rules_channel.send(f"{member.mention} اقرأ القوانين واضغط الموافقة:", embed=rules_embed(), view=RulesView())

async def rebuild_server(interaction: discord.Interaction):
    guild = interaction.guild
    me = guild.me
    # Preflight before any destructive operation, so missing permissions cannot leave a half-wiped server.
    missing = []
    if not me.guild_permissions.manage_channels:
        missing.append("Manage Channels")
    if not me.guild_permissions.manage_roles:
        missing.append("Manage Roles")
    target = guild.get_member(OWNER_USER_ID)
    if target is None:
        try:
            target = await guild.fetch_member(OWNER_USER_ID)
        except discord.NotFound:
            target = None
    if target is not None and target.id != guild.owner_id and target.top_role >= me.top_role:
        missing.append("Move the bot's top role ABOVE the configured Owner account's highest role")
    if missing:
        await interaction.followup.send(
            "Rebuild stopped BEFORE deleting anything. The bot is missing: **"
            + ", ".join(missing)
            + "**. Enable these permissions on the bot's server role, save, then run /setup again.",
            ephemeral=True,
        )
        return
    made_roles, made_channels = [], []

    # Delete all channels first, including categories, text, voice and forum channels.
    for channel in list(guild.channels):
        try:
            await channel.delete(reason="NOXcraft full server rebuild")
        except discord.Forbidden:
            log.warning("Could not delete channel %s (%s)", channel.name, channel.id)

    # Delete ordinary roles the bot can manage. @everyone and managed/higher roles are protected.
    for role in sorted(list(guild.roles), key=lambda r: r.position, reverse=True):
        if role.is_default() or role.managed or role >= me.top_role:
            continue
        try:
            await role.delete(reason="NOXcraft full server rebuild")
        except discord.Forbidden:
            log.warning("Could not delete role %s (%s)", role.name, role.id)

    # Recreate roles with actual permission presets.
    created_roles = {}
    for name, color in RANKS:
        role = await guild.create_role(
            name=name, colour=discord.Colour(color),
            permissions=rank_permissions(name),
            hoist=name in STAFF_ROLES, mentionable=(name in {"VIP", "Media"}),
            reason="NOXcraft fresh setup",
        )
        created_roles[name] = role
        made_roles.append(name)

    # Arrange roles from Owner (highest) down to Player, directly below the bot.
    ordered = [created_roles[name] for name, _ in RANKS]
    top_position = me.top_role.position - 1
    positions = {role: top_position - index for index, role in enumerate(ordered)}
    await guild.edit_role_positions(positions=positions)

    # Give the configured account the Owner rank. Discord itself controls actual server ownership.
    target = guild.get_member(OWNER_USER_ID)
    if target is None:
        try:
            target = await guild.fetch_member(OWNER_USER_ID)
        except discord.NotFound:
            target = None
    owner_role = created_roles["Owner"]
    if target is not None and target.id != guild.owner_id and target.top_role < me.top_role:
        await target.add_roles(owner_role, reason="Assign NOXcraft Owner rank")
    elif target is not None and target.id == guild.owner_id:
        log.info("Target account is already the actual server owner.")
    elif target is None:
        log.warning("Configured Owner account %s is not a member of this server.", OWNER_USER_ID)

    # Public information is readable; only explicitly open channels allow Player chat.
    open_text_channels = {
        "💬・general-chat", "🤝・introductions", "🏢・companies", "📸・media",
        "🤖・bot-commands", "🧭・minecraft", "🎉・events", "💡・suggestions",
        "📝・company-applications", "🤝・company-partnerships", "💳・bank-support",
        "🛒・trading", "🐛・bug-reports", "🎬・content-creators", "📷・screenshots",
        "🎨・fan-art",
    }
    private_channels = {"💼・company-chat"}
    read_only = {
        "👋・welcome", "📜・rules", "📢・announcements", "🎭・get-roles",
        "🏆・leaderboards", "🏢・company-directory", "📣・company-news",
        "🏦・bank-info", "📊・market-prices", "🎫・open-a-ticket",
        "⚖️・ban-appeals", "📖・server-guide", "🧭・worlds-guide",
        "💰・economy-guide", "🛡️・security-guide", "❓・faq",
    }
    player_role = created_roles["Player"]
    for cat_name, channels in LAYOUT.items():
        private = cat_name == "🛡️・STAFF HQ"
        voice_category = cat_name == "🔊・VOICE LOUNGE"
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=not private, send_messages=False, add_reactions=False,
                connect=False if voice_category else None,
            ),
            player_role: discord.PermissionOverwrite(
                view_channel=not private, send_messages=False, read_message_history=True,
                add_reactions=True, connect=True if voice_category else None,
                speak=True if voice_category else None,
            ),
            me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True,
                                            read_message_history=True, connect=True, speak=True),
        }
        for role in created_roles.values():
            if role.name in STAFF_ROLES:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True,
                    manage_messages=role.name in {"Owner", "Co-Owner", "Manager", "Admin", "Moderator"},
                    connect=True, speak=True
                )
        category = await guild.create_category(cat_name, overwrites=overwrites)
        for channel_name, topic in channels:
            channel_overwrites = dict(category.overwrites)
            is_voice = voice_category
            if channel_name in open_text_channels:
                channel_overwrites[player_role] = discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True,
                    add_reactions=True, attach_files=True, embed_links=True
                )
            if channel_name in private_channels:
                channel_overwrites[guild.default_role] = discord.PermissionOverwrite(view_channel=False, send_messages=False)
                channel_overwrites[player_role] = discord.PermissionOverwrite(view_channel=False, send_messages=False)
            if channel_name == "🔒・Staff Voice":
                channel_overwrites[guild.default_role] = discord.PermissionOverwrite(view_channel=False, connect=False)
                channel_overwrites[player_role] = discord.PermissionOverwrite(view_channel=False, connect=False)
                for role in created_roles.values():
                    if role.name in STAFF_ROLES:
                        channel_overwrites[role] = discord.PermissionOverwrite(view_channel=True, connect=True, speak=True)
            if is_voice:
                await guild.create_voice_channel(
                    channel_name, category=category, overwrites=channel_overwrites,
                    reason="NOXcraft voice room setup"
                )
            else:
                if channel_name in open_text_channels:
                    policy = "OPEN CHAT • Players and staff can send messages."
                elif channel_name in private_channels:
                    policy = "PRIVATE • Staff roles only."
                elif channel_name in read_only:
                    policy = "READ ONLY • Members can view; only staff/bots can publish."
                else:
                    policy = "STAFF POSTING • Members can read; only staff can publish."
                base_topic = topic or "NOXcraft community channel."
                final_topic = f"{base_topic} | {policy}"
                await guild.create_text_channel(
                    channel_name, topic=final_topic[:1024], category=category,
                    overwrites=channel_overwrites, reason="NOXcraft text channel setup"
                )
            made_channels.append(channel_name)

    rules_ch = discord.utils.get(guild.text_channels, name="📜・rules")
    if rules_ch:
        await rules_ch.send(embed=rules_embed(), view=RulesView())
    ticket_ch = discord.utils.get(guild.text_channels, name="🎫・open-a-ticket")
    if ticket_ch:
        e = discord.Embed(
            title="🎫 NOXCRAFT • SUPPORT CENTER",
            description="Click the button below to create a private ticket with our staff team.",
            color=0xD4AF37,
        )
        await ticket_ch.send(embed=e, view=TicketPanelView())
    await interaction.followup.send(
        f"Fresh setup complete. Roles created: {len(made_roles)} | Channels created: {len(made_channels)}. "
        "Protected roles (including @everyone, managed roles and roles at/above the bot) were not deleted.",
        ephemeral=True,
    )


class RebuildConfirmView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    @discord.ui.button(label="DELETE EVERYTHING & REBUILD", style=discord.ButtonStyle.danger, emoji="⚠️")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild or interaction.user.id != interaction.guild.owner_id:
            return await interaction.response.send_message(
                "Only the server owner can confirm a full rebuild.", ephemeral=True
            )
        await interaction.response.defer(ephemeral=True, thinking=True)
        await rebuild_server(interaction)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="Rebuild cancelled. Nothing was deleted.", view=None)


@bot.tree.command(name="setup", description="Delete old server channels and roles, then rebuild NOXcraft")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
async def setup_server(interaction: discord.Interaction):
    if interaction.user.id != interaction.guild.owner_id:
        return await interaction.response.send_message(
            "For safety, only the server owner can start a full server rebuild.", ephemeral=True
        )
    await interaction.response.send_message(
        "⚠️ **FINAL WARNING:** This will permanently delete every channel and all deletable roles, "
        "then recreate the NOXcraft layout. Messages and channel history will be lost. "
        "The @everyone role, integration-managed roles, and roles at/above the bot's highest role are protected. "
        "Press the red button only if you are certain.",
        view=RebuildConfirmView(), ephemeral=True,
    )

@bot.tree.command(name="ban", description="Ban a member with a reason and appeal link")
@app_commands.guild_only()
@app_commands.default_permissions(ban_members=True)
@app_commands.describe(member="Member to ban", reason="Reason shown to the member")
async def ban_member(interaction: discord.Interaction, member: discord.Member, reason: str):
    if member.id == interaction.user.id or member == interaction.guild.owner:
        return await interaction.response.send_message("لا يمكن حظر هذا العضو.", ephemeral=True)
    if member.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
        return await interaction.response.send_message("لا يمكنك حظر عضو رتبته مساوية أو أعلى من رتبتك.", ephemeral=True)
    dm = discord.Embed(title="⛔ YOU HAVE BEEN BANNED • NOXCRAFT", description=f"**Reason:** {reason}\n\nJoin the NOXcraft Discord and use the button below to request an appeal.", color=0xE74C3C)
    dm.add_field(name="Discord", value=SERVER_INVITE, inline=False)
    await interaction.response.defer(ephemeral=True)
    try:
        await member.send(embed=dm, view=AppealView())
    except discord.Forbidden:
        pass
    await member.ban(reason=f"{interaction.user} | {reason}", delete_message_days=0)
    log_ch = discord.utils.get(interaction.guild.text_channels, name="🧾・ban-logs")
    if log_ch:
        await log_ch.send(embed=discord.Embed(title="🔨 Ban", description=f"**العضو:** {member.mention}\n**بواسطة:** {interaction.user.mention}\n**Reason:** {reason}", color=0xE74C3C))
    await interaction.followup.send(f"Banned {member}. A DM was sent if their privacy settings allow it.", ephemeral=True)

@bot.tree.command(name="event", description="Publish an announcement in the events channel")
@app_commands.guild_only()
@app_commands.default_permissions(manage_events=True)
@app_commands.describe(title="Event title", details="Event details, schedule and prizes")
async def publish_event(interaction: discord.Interaction, title: str, details: str):
    channel = discord.utils.get(interaction.guild.text_channels, name="🎉・events")
    if not channel:
        return await interaction.response.send_message("شغّل /setup أولاً لإنشاء قناة الفعاليات.", ephemeral=True)
    e = discord.Embed(title=f"🎉 {title}", description=details, color=0xD4AF37)
    e.set_footer(text=f"NOXcraft Events • By {interaction.user.display_name}")
    await channel.send("@here", embed=e)
    await interaction.response.send_message("Event announcement published.", ephemeral=True)

if not TOKEN or not GUILD_ID:
    raise SystemExit("ضع DISCORD_TOKEN و GUILD_ID داخل ملف .env قبل التشغيل.")
bot.run(TOKEN)
