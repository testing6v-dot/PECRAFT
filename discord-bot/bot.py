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

RANKS = [
    ("Owner", 0xD4AF37), ("Co-Owner", 0x9B59B6), ("Manager", 0xE67E22),
    ("Admin", 0xE74C3C), ("Moderator", 0x3498DB), ("Helper", 0x1ABC9C),
    ("Media", 0xE056FD), ("VIP", 0xF1C40F), ("Player", 0x95A5A6),
]
STAFF_ROLES = {"Owner", "Co-Owner", "Manager", "Admin", "Moderator", "Helper"}

LAYOUT = {
    "📌・START HERE": [
        ("👋・welcome", "ترحيب بالأعضاء الجدد"),
        ("📜・rules", "قوانين NOXcraft والموافقة عليها"),
        ("📢・announcements", "إعلانات الإدارة"),
        ("🎭・get-roles", "الأدوار والتنبيهات"),
    ],
    "💬・COMMUNITY": [
        ("💬・general-chat", "الدردشة العامة"),
        ("🤝・introductions", "عرّفنا بنفسك"),
        ("🏢・companies", "الشركات والمشاريع داخل المجتمع"),
        ("📸・media", "صور ومقاطع وإنجازات"),
        ("🤖・bot-commands", "أوامر البوت"),
    ],
    "🎮・GAMES & EVENTS": [
        ("🧭・minecraft", "أخبار وعوالم ماينكرافت"),
        ("🎉・events", "الفعاليات والمسابقات"),
        ("🏆・leaderboards", "النتائج ولوحات الصدارة"),
        ("💡・suggestions", "اقتراحات المجتمع"),
    ],
    "🏢・COMPANIES": [
        ("🏢・company-directory", "دليل الشركات والمجموعات"),
        ("📝・company-applications", "طلبات إنشاء شركة"),
        ("📣・company-news", "إعلانات الشركات"),
        ("🤝・company-partnerships", "الشراكات والتعاون"),
        ("💼・company-chat", "نقاشات أصحاب الشركات"),
    ],
    "🏦・BANK & ECONOMY": [
        ("🏦・bank-info", "معلومات البنك والأنظمة الاقتصادية داخل اللعبة"),
        ("💳・bank-support", "استفسارات البنك داخل اللعبة"),
        ("📊・market-prices", "أسعار السوق والتجارة"),
        ("🛒・trading", "التبادل والتجارة بين اللاعبين"),
    ],
    "🎫・SUPPORT CENTER": [
        ("🎫・open-a-ticket", "افتح تذكرة دعم أو استفسار"),
        ("⚖️・ban-appeals", "معلومات استئناف قرارات الحظر"),
        ("🐛・bug-reports", "الإبلاغ عن المشاكل والأخطاء"),
        ("💡・staff-requests", "طلبات الإدارة والمساعدة"),
    ],
    "📚・GUIDES & INFO": [
        ("📖・server-guide", "شرح السيرفر وطريقة اللعب"),
        ("🧭・worlds-guide", "شرح العوالم والانتقال بينها"),
        ("💰・economy-guide", "شرح الاقتصاد والمتاجر"),
        ("🛡️・security-guide", "نصائح حماية الحساب"),
        ("❓・faq", "الأسئلة المتكررة"),
    ],
    "🎨・CREATORS": [
        ("🎬・content-creators", "صناع المحتوى"),
        ("📷・screenshots", "لقطات من اللعب"),
        ("🎨・fan-art", "تصميمات ورسومات المجتمع"),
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
        ("📋・staff-chat", "دردشة الطاقم"),
        ("🚨・mod-alerts", "تنبيهات الإشراف"),
        ("🧾・ban-logs", "سجل العقوبات"),
        ("🗂️・staff-notes", "ملاحظات داخلية"),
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
        title="📜 قوانين NOXcraft",
        description="اقرأ القوانين التالية ثم اضغط **أوافق على القوانين** للمتابعة.",
        color=0xD4AF37,
    )
    e.add_field(name="القوانين", value="\n".join(f"**{i}.** {rule}" for i, rule in enumerate(RULES, 1)), inline=False)
    e.set_footer(text=f"NOXcraft • Rules v{RULES_VERSION}")
    return e

class RulesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="أوافق على القوانين", style=discord.ButtonStyle.success, emoji="✅", custom_id="nox:rules:accept")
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
        await interaction.response.send_message("تم تسجيل موافقتك. أهلاً بك في NOXcraft!", ephemeral=True)

    @discord.ui.button(label="لا أوافق", style=discord.ButtonStyle.danger, emoji="✖️", custom_id="nox:rules:decline")
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("لن تتمكن من المشاركة دون الموافقة على القوانين. سيتم إخراجك من السيرفر.", ephemeral=True)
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
            return await interaction.response.send_message("افتح التذكرة من داخل السيرفر.", ephemeral=True)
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
        await ch.send(f"{interaction.user.mention} اشرح طلبك هنا. فريق NOXcraft هيساعدك.")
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

@bot.tree.command(name="setup", description="إنشاء وتجهيز أقسام وقنوات ورتب NOXcraft")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
async def setup_server(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True, thinking=True)
    guild = interaction.guild
    made_roles, made_channels = [], []
    for name, color in reversed(RANKS):
        if not discord.utils.get(guild.roles, name=name):
            await guild.create_role(name=name, colour=discord.Colour(color), hoist=name in STAFF_ROLES, mentionable=False, reason="NOXcraft server setup")
            made_roles.append(name)
    for cat_name, channels in LAYOUT.items():
        category = discord.utils.get(guild.categories, name=cat_name)
        if category is None:
            private = cat_name == "🛡️・STAFF HQ"
            gated = cat_name in {"💬・COMMUNITY", "🎮・GAMES & EVENTS", "🔊・VOICE LOUNGE"}
            overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=not private, send_messages=False if gated else None, connect=False if cat_name == "🔊・VOICE LOUNGE" else None)}
            player_role = discord.utils.get(guild.roles, name="Player")
            if player_role and gated:
                overwrites[player_role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, connect=True, speak=True)
            if private or gated:
                for role in guild.roles:
                    if role.name in STAFF_ROLES:
                        overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, connect=True, speak=True)
            category = await guild.create_category(cat_name, overwrites=overwrites)
        # بوابة الموافقة تطبق أيضًا على الأقسام الموجودة مسبقًا.
        gated = cat_name in {"💬・COMMUNITY", "🎮・GAMES & EVENTS", "🔊・VOICE LOUNGE"}
        player_role = discord.utils.get(guild.roles, name="Player")
        if gated:
            await category.set_permissions(guild.default_role, view_channel=True, send_messages=False, connect=False if cat_name == "🔊・VOICE LOUNGE" else None)
            if player_role:
                await category.set_permissions(player_role, view_channel=True, send_messages=True, connect=True, speak=True)
        for channel_name, topic in channels:
            if channel_name.startswith(("🔊", "🎮", "🎵")) and cat_name == "🔊・VOICE LOUNGE":
                if not discord.utils.get(guild.voice_channels, name=channel_name):
                    await guild.create_voice_channel(channel_name, category=category)
                    made_channels.append(channel_name)
            elif not discord.utils.get(guild.text_channels, name=channel_name):
                private = cat_name == "🛡️・STAFF HQ"
                overwrites = None
                if private:
                    overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
                    for role in guild.roles:
                        if role.name in STAFF_ROLES:
                            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
                await guild.create_text_channel(channel_name, topic=topic, category=category, overwrites=overwrites)
                made_channels.append(channel_name)
    rules_ch = discord.utils.get(guild.text_channels, name="📜・rules")
    if rules_ch and not any(m.author == bot.user for m in await rules_ch.history(limit=30)):
        await rules_ch.send(embed=rules_embed(), view=RulesView())
    ticket_ch = discord.utils.get(guild.text_channels, name="🎫・open-a-ticket")
    if ticket_ch and not any(m.author == bot.user for m in await ticket_ch.history(limit=30)):
        e = discord.Embed(title="🎫 NOXcraft Support", description="اضغط الزر لفتح تذكرة خاصة مع فريق الإدارة.", color=0xD4AF37)
        await ticket_ch.send(embed=e, view=TicketPanelView())
    await interaction.followup.send(
        f"خلصت التجهيز. رتب جديدة: {len(made_roles)} | قنوات جديدة: {len(made_channels)}.\n"
        "تم قفل الكتابة في أقسام المجتمع حتى يوافق العضو ويحصل على Player. ارفع رتبة البوت يدويًا فوق الرتب التي أنشأها. يلزم Unban Members لزر استئناف المحظورين.",
        ephemeral=True,
    )

@bot.tree.command(name="ban", description="حظر عضو مع سبب وإرسال رابط الاستئناف")
@app_commands.guild_only()
@app_commands.default_permissions(ban_members=True)
@app_commands.describe(member="العضو المراد حظره", reason="سبب الحظر الذي سيظهر للاعب")
async def ban_member(interaction: discord.Interaction, member: discord.Member, reason: str):
    if member.id == interaction.user.id or member == interaction.guild.owner:
        return await interaction.response.send_message("لا يمكن حظر هذا العضو.", ephemeral=True)
    if member.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
        return await interaction.response.send_message("لا يمكنك حظر عضو رتبته مساوية أو أعلى من رتبتك.", ephemeral=True)
    dm = discord.Embed(title="⛔ تم حظرك من NOXcraft", description=f"**السبب:** {reason}\n\nيمكنك الانضمام إلى ديسكورد السيرفر وفتح تذكرة استئناف من الزر أدناه.", color=0xE74C3C)
    dm.add_field(name="Discord", value=SERVER_INVITE, inline=False)
    await interaction.response.defer(ephemeral=True)
    try:
        await member.send(embed=dm, view=AppealView())
    except discord.Forbidden:
        pass
    await member.ban(reason=f"{interaction.user} | {reason}", delete_message_days=0)
    log_ch = discord.utils.get(interaction.guild.text_channels, name="🧾・ban-logs")
    if log_ch:
        await log_ch.send(embed=discord.Embed(title="🔨 Ban", description=f"**العضو:** {member.mention}\n**بواسطة:** {interaction.user.mention}\n**السبب:** {reason}", color=0xE74C3C))
    await interaction.followup.send(f"تم حظر {member} بالسبب المحدد. تم إرسال رسالة خاصة إن كانت الرسائل الخاصة متاحة.", ephemeral=True)

@bot.tree.command(name="event", description="نشر فعالية في قناة الفعاليات")
@app_commands.guild_only()
@app_commands.default_permissions(manage_events=True)
@app_commands.describe(title="عنوان الفعالية", details="تفاصيل الفعالية والموعد والجوائز")
async def publish_event(interaction: discord.Interaction, title: str, details: str):
    channel = discord.utils.get(interaction.guild.text_channels, name="🎉・events")
    if not channel:
        return await interaction.response.send_message("شغّل /setup أولاً لإنشاء قناة الفعاليات.", ephemeral=True)
    e = discord.Embed(title=f"🎉 {title}", description=details, color=0xD4AF37)
    e.set_footer(text=f"NOXcraft Events • By {interaction.user.display_name}")
    await channel.send("@here", embed=e)
    await interaction.response.send_message("تم نشر الفعالية.", ephemeral=True)

if not TOKEN or not GUILD_ID:
    raise SystemExit("ضع DISCORD_TOKEN و GUILD_ID داخل ملف .env قبل التشغيل.")
bot.run(TOKEN)
