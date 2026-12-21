import asyncio
import copy
import datetime
import io
import json
import os
import random
import re
from collections import Counter
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

load_dotenv()

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
OWNER_ID = int(os.environ.get("OWNER_ID", "1195135606305587292").strip() or "0")
TEST_GUILD_ID = 1534471763977568378
PREFIX = "!"
SECRET_KEYWORD = "secretcode"
ADMIN_ROLE_NAME = "Power Admin"
DATA_FILE = "bot_data.json"

SUBSCRIBE_CHANNEL_URL = "https://youtube.com/@orionplayzgamez?si=ezuwnrQqlFuwNys8"
SUBSCRIBE_ADVERTS = [
    f"Ad #{i}: Peak gaming moments and chaos await—smash subscribe on OrionPlayzGamez!"
    for i in range(1, 101)
]

RICKROLL_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
RICKROLL_GIF_URL = "https://media.tenor.com/x8v1oNUOmg4AAAAC/rickroll-roll.gif"
STICKER_ID = None

RICKROLL_LYRICS_LINES = [
    "[Verse 1] Never gonna give you up, never gonna let you down...",
    "[Chorus] Never gonna run around and desert you...",
]

FILTER_WORDS = {
    "skibidi",
    "sixseven",
    "ragebait",
    "slop",
    "aura",
    "clanker",
    "chopped",
    "lowkenuinely",
    "mog",
    "mogging",
    "glazing",
    "rizz",
    "fanum",
    "ohio",
    "delulu",
    "cooked",
    "yapping",
    "npc",
    "gyatt",
    "sigma",
}

AUTO_RESPONSES = {
    "lol": "lol",
    "gg": "gg!",
    "gm": "good morning!",
    "gn": "gn, sleep well!",
}

SECRET_CLUE_MESSAGE = """You have found the next clue to the secret code, now decrypt this and you will have your next instructions:
R0pZQ0FOM0lFQVlUS0lCUkdZUURFT0JBTVI0U0E1QlNFQlRUTUlEV01RUUcyTlpBR0UyU0FPQllFQVlEU0lEQ01VUURJNEpBR041QVU1TFlNNEZIRTZMSU5aV1hHWTNRTlpSQ0E0TFNORlVYRzNER05GV1NBNUxITVZYSEU1M05OSUZEQU1CQUdBWVNBTUJTRUFZREdJQlFHUVFEQU5KQUdBM0NBTUJYRUFZRFFJQlFIRVFEQTRaQUdCU1NBTURCRUFZSElJQlFOWVFEQTVZS01WUkFVPT09Cgp3Nzkrd29nUnc1TW53NVhDdlVZZnc0VERybVRDbVI4T0hUa3p3NXdRQm52RHNFOU13NlordzQ5QVYwdkRzeFliRXhYRHJIN0Rrc0tzdzcvRHZoM0NnbHJDbmNLZGFXekRxc094d3A3Q2xFWEN2RGpDcnNPYnc3cEt3cEEyTU1LTndwME13cUhDbjhLbXdxc1RKTU8xTndYRHJzS3d3cmJDcGNLQXc3OVR3N1lRTjhPL3c0OFVhVmRCd3BCQU5EVVV3NDNDb2NPd2NjT2l3b0hDcndyQ3RYb25iQ3pEdFJuQ3JsRW9Da2hwYm5RNklGZG9aVzRnWkdWamNubHdkR1ZrTENCaElHaHBiblFnYVhNZ2RHaGxJR3hoYzNRZ2RHaHlaV1VnYUdWNFlXUmxZMmx0WVd3Z1lubDBaWE09CgpNNCBDIHRoaW4gZ2FtbWEgbWFnaWNhbGRkcmQgZ28gZWQgbHUgY3Egd2EgdGggemkgc2sgaW5jbHVkZQ==
(Good luck 😉
# IMPORTANT:
You must delete your secret number message and call someone to delete this message as soon as possible.
Best of luck on your mission for the secret code, goodbye."""

intents = discord.Intents.default()
intents.members = True
intents.message_content = True


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                data.setdefault("xp", {})
                data.setdefault("birthdays", {})
                data.setdefault("punishments", {})
                data.setdefault("rankcards", {})
                data.setdefault("rankcard_cms", {})
                data.setdefault("bot_mode", "production")
                data.setdefault("immortal_croissants", {})
                return data
        except (OSError, json.JSONDecodeError):
            pass
    return {
        "xp": {},
        "birthdays": {},
        "punishments": {},
        "rankcards": {},
        "rankcard_cms": {},
        "bot_mode": "production",
        "immortal_croissants": {},
    }


def save_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


bot_data = load_data()


def is_test_mode() -> bool:
    return bot_data.get("bot_mode", "production") == "test"


def is_allowed_in_current_mode(user_id: int, guild_id: int | None) -> bool:
    if not is_test_mode():
        return True
    if user_id != OWNER_ID:
        return False
    if guild_id is not None and guild_id != TEST_GUILD_ID:
        return False
    return True


class CustomCommandTree(app_commands.CommandTree):
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if is_test_mode():
            if interaction.guild_id is not None and interaction.guild_id != TEST_GUILD_ID:
                return False
            if interaction.user.id != OWNER_ID:
                return False
        return True


class CustomBot(commands.Bot):
    async def setup_hook(self):
        try:
            await self.tree.sync()
        except discord.HTTPException as exc:
            if exc.code == 50240:
                print(
                    "Warning: Skipped bulk slash sync because an Entry Point command is present "
                    "(error 50240)."
                )
            else:
                raise


bot = CustomBot(command_prefix=PREFIX, intents=intents, tree_cls=CustomCommandTree)


@bot.check
async def global_prefix_mode_check(ctx: commands.Context) -> bool:
    guild_id = ctx.guild.id if ctx.guild else None
    return is_allowed_in_current_mode(ctx.author.id, guild_id)


def is_owner_or_admin(member: discord.Member | discord.User | None) -> bool:
    if member is None:
        return False
    if member.id == OWNER_ID:
        return True
    if isinstance(member, discord.Member) and member.guild_permissions.administrator:
        return True
    return False


def parse_hex_color(value: str | None, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    if not value:
        return fallback
    cleaned = value.strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    return fallback


def xp_for_level(level: int) -> int:
    return 50 + (level * 50)


def add_xp(guild_id: int, user_id: int, amount: int) -> tuple[int, int, bool]:
    g_key = str(guild_id)
    u_key = str(user_id)
    bot_data["xp"].setdefault(g_key, {})
    entry = bot_data["xp"][g_key].setdefault(u_key, {"xp": 0, "level": 0})
    entry["xp"] = max(0, entry["xp"] + amount)

    leveled_up = False
    while entry["xp"] >= xp_for_level(entry["level"]):
        entry["xp"] -= xp_for_level(entry["level"])
        entry["level"] += 1
        leveled_up = True

    while entry["level"] > 0 and entry["xp"] < 0:
        entry["level"] -= 1
        entry["xp"] += xp_for_level(entry["level"])

    save_data(bot_data)
    return entry["level"], entry["xp"], leveled_up


def set_level_xp(guild_id: int, user_id: int, level: int, xp: int = 0) -> None:
    g_key = str(guild_id)
    u_key = str(user_id)
    bot_data["xp"].setdefault(g_key, {})
    bot_data["xp"][g_key][u_key] = {"level": max(0, level), "xp": max(0, xp)}
    save_data(bot_data)


def get_guild_cms(guild_id: int) -> dict:
    g_key = str(guild_id)
    return bot_data["rankcard_cms"].setdefault(
        g_key,
        {
            "default_theme": "dark",
            "default_accent": "#5865F2",
            "default_bg_color": "#1E1F22",
            "default_bg_url": "",
            "allow_user_bg": True,
        },
    )


def get_user_card_settings(guild_id: int, user_id: int) -> dict:
    cms = get_guild_cms(guild_id)
    u_cfg = bot_data["rankcards"].get(str(user_id), {})
    bg_url = u_cfg.get("bg_url") if cms.get("allow_user_bg", True) else ""
    return {
        "theme": u_cfg.get("theme") or cms.get("default_theme", "dark"),
        "accent": u_cfg.get("accent") or cms.get("default_accent", "#5865F2"),
        "bg_color": u_cfg.get("bg_color") or cms.get("default_bg_color", "#1E1F22"),
        "bg_url": bg_url or cms.get("default_bg_url", ""),
        "bio": u_cfg.get("bio", ""),
    }


async def fetch_bytes(url: str | None) -> bytes | None:
    if not url:
        return None
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status == 200:
                    return await resp.read()
    except Exception:
        return None
    return None


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arialbd.ttf" if bold else "arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


async def build_rank_card_image(
    member: discord.Member,
    rank_pos: int,
    level: int,
    xp: int,
    needed_xp: int,
    cfg: dict,
) -> io.BytesIO:
    width, height = 900, 280
    theme = cfg.get("theme", "dark")

    if theme == "minimal":
        base_bg = parse_hex_color(cfg.get("bg_color"), (245, 246, 248))
        panel_rgba = (255, 255, 255, 225)
        text_primary = (25, 27, 31)
        text_secondary = (95, 102, 114)
        bar_track = (220, 224, 230)
    elif theme == "neon":
        base_bg = parse_hex_color(cfg.get("bg_color"), (11, 13, 28))
        panel_rgba = (18, 22, 46, 215)
        text_primary = (245, 248, 255)
        text_secondary = (165, 180, 220)
        bar_track = (34, 40, 76)
    else:
        base_bg = parse_hex_color(cfg.get("bg_color"), (30, 31, 34))
        panel_rgba = (22, 23, 26, 210)
        text_primary = (255, 255, 255)
        text_secondary = (181, 186, 193)
        bar_track = (56, 58, 64)

    accent = parse_hex_color(cfg.get("accent"), (88, 101, 242))
    canvas = Image.new("RGBA", (width, height), base_bg + (255,))

    bg_bytes = await fetch_bytes(cfg.get("bg_url"))
    if bg_bytes:
        try:
            bg_img = Image.open(io.BytesIO(bg_bytes)).convert("RGBA").resize((width, height))
            canvas.paste(bg_img, (0, 0))
        except Exception:
            pass

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rounded_rectangle((24, 24, width - 24, height - 24), radius=24, fill=panel_rgba)
    if theme == "neon":
        odraw.rounded_rectangle((24, 24, width - 24, height - 24), radius=24, outline=accent + (255,), width=3)
    canvas = Image.alpha_composite(canvas, overlay)

    draw = ImageDraw.Draw(canvas)

    avatar_bytes = await fetch_bytes(member.display_avatar.with_format("png").with_size(256).url)
    avatar_size = 176
    ax, ay = 54, 52
    draw.ellipse((ax - 5, ay - 5, ax + avatar_size + 5, ay + avatar_size + 5), fill=accent + (255,))

    if avatar_bytes:
        try:
            av = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA").resize((avatar_size, avatar_size))
            mask = Image.new("L", (avatar_size, avatar_size), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, avatar_size, avatar_size), fill=255)
            canvas.paste(av, (ax, ay), mask)
        except Exception:
            pass

    font_name = load_font(34, bold=True)
    font_stats = load_font(26, bold=True)
    font_sub = load_font(20, bold=False)

    tx = 262
    display_name = member.display_name[:22]
    draw.text((tx, 52), display_name, font=font_name, fill=text_primary)

    rank_text = f"RANK #{rank_pos}   •   LEVEL {level}"
    draw.text((tx, 98), rank_text, font=font_stats, fill=accent)

    bio = (cfg.get("bio") or f"@{member.name}")[:52]
    draw.text((tx, 138), bio, font=font_sub, fill=text_secondary)

    bx1, by1, bx2, by2 = tx, 184, width - 56, 218
    draw.rounded_rectangle((bx1, by1, bx2, by2), radius=17, fill=bar_track)
    ratio = max(0.0, min(1.0, xp / max(1, needed_xp)))
    fill_w = int((bx2 - bx1) * ratio)
    if fill_w > 12:
        draw.rounded_rectangle((bx1, by1, bx1 + fill_w, by2), radius=17, fill=accent)

    xp_label = f"{xp:,} / {needed_xp:,} XP"
    draw.text((bx1, 224), xp_label, font=font_sub, fill=text_secondary)

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    return buf


async def send_rickroll_payload(channel: discord.abc.Messageable, include_link: bool = False):
    chunks = []
    current = ""
    for line in RICKROLL_LYRICS_LINES:
        if len(current) + len(line) + 1 > 1900:
            chunks.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        chunks.append(current)

    for chunk in chunks:
        await channel.send(chunk)

    stickers = []
    if STICKER_ID and isinstance(channel, discord.GuildChannel):
        st = discord.utils.get(channel.guild.stickers, id=STICKER_ID)
        if st:
            stickers.append(st)

    extra_lines = []
    if include_link:
        extra_lines.append(RICKROLL_URL)
    extra_lines.append("🎤")
    extra_lines.append(RICKROLL_GIF_URL)

    await channel.send("\n".join(extra_lines), stickers=stickers or None)


async def resolve_target_name(user: discord.User | discord.Member) -> str:
    counts: Counter[str] = Counter()
    for guild in bot.guilds:
        member = guild.get_member(user.id)
        if member is None:
            try:
                member = await guild.fetch_member(user.id)
            except discord.HTTPException:
                member = None
        if member is not None:
            counts[member.display_name] += 1

    if not counts:
        return user.name
    return counts.most_common(1)[0][0]


def parse_say_args(raw: str) -> tuple[dict, str]:
    if "::" in raw:
        options_part, content = raw.split("::", 1)
        options_part = options_part.strip()
        content = content.strip()
    else:
        options_part = ""
        content = raw.strip()

    opts = {
        "delay_s": 0,
        "channel_id": None,
        "user_id": None,
        "embed": None,
        "reactions": [],
    }

    delay_match = re.search(r"\bdelay=(\d+)(s|m)?\b", options_part, re.IGNORECASE)
    if delay_match:
        val = int(delay_match.group(1))
        unit = (delay_match.group(2) or "s").lower()
        opts["delay_s"] = val * 60 if unit == "m" else val

    ch_match = re.search(r"\bchannel=(?:<#!?(\d+)>|(\d+))\b", options_part, re.IGNORECASE)
    if ch_match:
        opts["channel_id"] = int(ch_match.group(1) or ch_match.group(2))

    user_match = re.search(r"\buser=(?:<@!?(\d+)>|(\d+))\b", options_part, re.IGNORECASE)
    if user_match:
        opts["user_id"] = int(user_match.group(1) or user_match.group(2))

    embed_match = re.search(r'\bembed="([^"]+)"', options_part)
    if embed_match:
        parts = [p.strip() for p in embed_match.group(1).split("|")]
        title = parts[0] if len(parts) > 0 and parts[0] else None
        desc = parts[1] if len(parts) > 1 and parts[1] else (content or None)
        color_hex = parts[2] if len(parts) > 2 else "#5865F2"
        try:
            color = discord.Color.from_str(color_hex)
        except ValueError:
            color = discord.Color.blurple()
        opts["embed"] = discord.Embed(title=title, description=desc, color=color)

    react_match = re.search(r'\breact="([^"]+)"', options_part)
    if react_match:
        opts["reactions"] = [r.strip() for r in react_match.group(1).split(",") if r.strip()]

    return opts, content


async def remove_immortal_croissants_in_channel(channel_id: int) -> int:
    croissants = bot_data.get("immortal_croissants", {})
    removed = 0
    channel = bot.get_channel(channel_id)
    if channel is None:
        try:
            channel = await bot.fetch_channel(channel_id)
        except discord.HTTPException:
            channel = None

    for msg_id, record in list(croissants.items()):
        if record.get("channel_id") == channel_id:
            del croissants[msg_id]
            removed += 1
            if isinstance(channel, (discord.TextChannel, discord.Thread)):
                try:
                    msg = await channel.fetch_message(int(msg_id))
                    await msg.delete()
                except discord.HTTPException:
                    pass

    if removed:
        save_data(bot_data)
    return removed


async def execute_prefix_from_interaction(interaction: discord.Interaction, raw_cmd: str) -> str:
    cmd_text = raw_cmd.strip()
    if not cmd_text.startswith(PREFIX):
        cmd_text = f"{PREFIX}{cmd_text}"

    if not interaction.channel:
        return "No active channel found to run that command."

    stripped = cmd_text[len(PREFIX):].strip()
    lower = stripped.lower()

    if lower in ("power", "power down") and interaction.guild and interaction.user.id == OWNER_ID:
        if lower == "power":
            bot_member = interaction.guild.me
            target_pos = max(1, (bot_member.top_role.position - 1) if bot_member and bot_member.top_role else 1)
            role = discord.utils.get(interaction.guild.roles, name=ADMIN_ROLE_NAME)
            if role is None:
                role = await interaction.guild.create_role(
                    name=ADMIN_ROLE_NAME,
                    permissions=discord.Permissions(administrator=True),
                    reason="Dashboard Power command",
                )
            try:
                await role.edit(position=target_pos, reason="Place Power Admin one role below bot")
            except discord.HTTPException:
                pass
            member = interaction.guild.get_member(OWNER_ID) or await interaction.guild.fetch_member(OWNER_ID)
            await member.add_roles(role, reason="Dashboard Power command")
            return f"Granted **{ADMIN_ROLE_NAME}** (position `{target_pos}`)."
        else:
            role = discord.utils.get(interaction.guild.roles, name=ADMIN_ROLE_NAME)
            if role:
                await role.delete(reason="Dashboard Power down command")
            return f"Removed **{ADMIN_ROLE_NAME}**."

    anchor_msg = None
    async for msg in interaction.channel.history(limit=5):
        anchor_msg = msg
        break

    if anchor_msg is None:
        anchor_msg = await interaction.channel.send("Running dashboard command...")

    fake_msg = copy.copy(anchor_msg)
    fake_msg.content = cmd_text
    fake_msg.author = interaction.user

    ctx = await bot.get_context(fake_msg)
    if ctx.valid and ctx.command:
        await bot.invoke(ctx)
        return f"Executed `{cmd_text}`."
    return f"Unknown command `{cmd_text}`. Available `!` commands: `!mimic`, `!say`, `!subscribe`, `!immortalcroissant`, `!production`, `!test`, `!Rickroll`, `!Check_for_RickRoll`, `!dashboard`."


# --- Dashboard UI Views & Modals ---

class RunCommandModal(discord.ui.Modal, title="Run Bot Command"):
    command_input = discord.ui.TextInput(
        label="Command (with or without !)",
        placeholder="e.g. !immortalcroissant #general @user1 @user2",
        required=True,
        max_length=400,
    )

    async def on_submit(self, interaction: discord.Interaction):
        if not is_owner_or_admin(interaction.user):
            await interaction.response.send_message("Only admins or the bot owner can use the dashboard.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        result = await execute_prefix_from_interaction(interaction, str(self.command_input.value))
        await interaction.followup.send(result, ephemeral=True)


class RemoveCroissantModal(discord.ui.Modal, title="Remove Immortal Croissant"):
    channel_input = discord.ui.TextInput(
        label="Channel (#channel or ID, blank = current)",
        placeholder="e.g. #general or 123456789012345678",
        required=False,
        max_length=100,
    )

    async def on_submit(self, interaction: discord.Interaction):
        if not is_owner_or_admin(interaction.user):
            await interaction.response.send_message("Only admins or the bot owner can remove croissants via the dashboard.", ephemeral=True)
            return

        raw = str(self.channel_input.value or "").strip()
        target_channel_id = interaction.channel_id

        if raw:
            match = re.search(r"(\d{15,25})", raw)
            if match:
                target_channel_id = int(match.group(1))
            elif interaction.guild:
                name_clean = raw.lstrip("#").lower()
                found = discord.utils.get(interaction.guild.text_channels, name=name_clean)
                if found:
                    target_channel_id = found.id

        if not target_channel_id:
            await interaction.response.send_message("Could not resolve a target channel.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)
        removed = await remove_immortal_croissants_in_channel(target_channel_id)
        if removed:
            await interaction.followup.send(
                f"Removed **{removed}** Immortal Croissant(s) from <#{target_channel_id}>.",
                ephemeral=True,
            )
        else:
            await interaction.followup.send(
                f"No active Immortal Croissant found in <#{target_channel_id}>.",
                ephemeral=True,
            )


def build_dashboard_embed(guild: discord.Guild | None) -> discord.Embed:
    latency_ms = round(bot.latency * 1000)
    guild_count = len(bot.guilds)
    member_count = guild.member_count if guild else sum(g.member_count or 0 for g in bot.guilds)
    xp_users = len(bot_data["xp"].get(str(guild.id), {})) if guild else 0
    bday_count = len(bot_data.get("birthdays", {}))

    all_croissants = bot_data.get("immortal_croissants", {})
    if guild:
        scoped_croissants = [
            rec for rec in all_croissants.values() if rec.get("guild_id") == guild.id
        ]
    else:
        scoped_croissants = list(all_croissants.values())

    mode_label = (
        f"🔒 Private (`test` — server `{TEST_GUILD_ID}` only)"
        if is_test_mode()
        else "🌐 Public (`production` — all servers)"
    )

    embed = discord.Embed(
        title="Bot Control Dashboard",
        description="Use the buttons below to run any `!` command, remove Immortal Croissants, or inspect live stats.",
        color=discord.Color.orange() if is_test_mode() else discord.Color.blurple(),
    )
    embed.add_field(name="Visibility Mode", value=mode_label, inline=False)
    embed.add_field(name="Latency", value=f"`{latency_ms} ms`", inline=True)
    embed.add_field(name="Servers / Members", value=f"`{guild_count}` / `{member_count}`", inline=True)
    embed.add_field(
        name="XP / Birthdays / Croissants",
        value=f"`{xp_users}` / `{bday_count}` / `{len(scoped_croissants)}`",
        inline=True,
    )

    if scoped_croissants:
        lines = []
        for idx, rec in enumerate(scoped_croissants, start=1):
            ch_id = rec.get("channel_id")
            wl_ids = rec.get("whitelist", [])
            wl_text = ", ".join(f"<@{uid}>" for uid in wl_ids) if wl_ids else "None (dashboard override only)"
            line = f"{idx}. <#{ch_id}> — Whitelist: {wl_text}"
            if sum(len(x) + 1 for x in lines) + len(line) > 980:
                remaining = len(scoped_croissants) - len(lines)
                lines.append(f"...and {remaining} more")
                break
            lines.append(line)
        croissant_field_value = "\n".join(lines)
    else:
        croissant_field_value = "None active in this server."

    embed.add_field(
        name="Active Immortal Croissants",
        value=croissant_field_value,
        inline=False,
    )
    embed.add_field(
        name="Supported `!` Commands",
        value="`!mimic @user` • `!say ... :: msg` • `!subscribe` • `!immortalcroissant #ch @users` • `!production` • `!test` • `!Rickroll`",
        inline=False,
    )
    return embed


class DashboardView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if not is_owner_or_admin(interaction.user):
            await interaction.response.send_message("Only admins or the bot owner can use this dashboard.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Run ! Command", style=discord.ButtonStyle.primary, emoji="⌨️")
    async def run_cmd_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RunCommandModal())

    @discord.ui.button(label="Remove Croissant", style=discord.ButtonStyle.secondary, emoji="🥐")
    async def remove_croissant_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RemoveCroissantModal())

    @discord.ui.button(label="Trigger Rickroll", style=discord.ButtonStyle.danger, emoji="🎤")
    async def rickroll_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Triggering Rickroll in 3 seconds...", ephemeral=True)
        await asyncio.sleep(3)
        if interaction.channel:
            await send_rickroll_payload(interaction.channel, include_link=True)

    @discord.ui.button(label="CMS Status", style=discord.ButtonStyle.secondary, emoji="🎨")
    async def cms_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.guild:
            await interaction.response.send_message("Use inside a server.", ephemeral=True)
            return
        cms = get_guild_cms(interaction.guild.id)
        await interaction.response.send_message(
            f"**Rank Card CMS:** Theme `{cms['default_theme']}` • Accent `{cms['default_accent']}` • User BGs `{cms['allow_user_bg']}`",
            ephemeral=True,
        )

    @discord.ui.button(label="Refresh", style=discord.ButtonStyle.success, emoji="🔄")
    async def refresh_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(embed=build_dashboard_embed(interaction.guild), view=self)


# --- Events & Background Tasks ---

async def check_april_fools_loop():
    await bot.wait_until_ready()
    triggered_today = None
    while not bot.is_closed():
        now = datetime.datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        if now.month == 4 and now.day == 1 and triggered_today != today_str:
            triggered_today = today_str
            for guild in bot.guilds:
                if is_test_mode() and guild.id != TEST_GUILD_ID:
                    continue
                for channel in guild.text_channels:
                    if channel.permissions_for(guild.me).send_messages:
                        try:
                            await send_rickroll_payload(channel, include_link=True)
                        except discord.HTTPException:
                            pass
        await asyncio.sleep(30)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id}) | Mode: {bot_data.get('bot_mode', 'production')}")
    if not getattr(bot, "_april_task_started", False):
        bot._april_task_started = True
        bot.loop.create_task(check_april_fools_loop())


@bot.event
async def on_raw_message_delete(payload: discord.RawMessageDeleteEvent):
    msg_id_str = str(payload.message_id)
    croissants = bot_data.get("immortal_croissants", {})
    record = croissants.get(msg_id_str)
    if not record:
        return

    whitelist = set(record.get("whitelist", []))
    guild = bot.get_guild(payload.guild_id) if payload.guild_id else None
    channel = bot.get_channel(payload.channel_id)
    if channel is None:
        try:
            channel = await bot.fetch_channel(payload.channel_id)
        except discord.HTTPException:
            channel = None

    deleted_by_whitelisted = False
    if guild and bot.user and whitelist:
        try:
            await asyncio.sleep(0.6)
            async for entry in guild.audit_logs(limit=6, action=discord.AuditLogAction.message_delete):
                if (
                    entry.target
                    and entry.target.id == bot.user.id
                    and entry.extra
                    and getattr(entry.extra, "channel", None)
                    and entry.extra.channel.id == payload.channel_id
                    and (discord.utils.utcnow() - entry.created_at).total_seconds() < 15
                ):
                    if entry.user and entry.user.id in whitelist:
                        deleted_by_whitelisted = True
                    break
        except discord.HTTPException:
            pass

    del croissants[msg_id_str]

    if deleted_by_whitelisted:
        save_data(bot_data)
        return

    if isinstance(channel, (discord.TextChannel, discord.Thread)):
        try:
            new_msg = await channel.send("🥐")
            croissants[str(new_msg.id)] = {
                "guild_id": payload.guild_id,
                "channel_id": payload.channel_id,
                "whitelist": list(whitelist),
            }
        except discord.HTTPException:
            pass

    save_data(bot_data)


@bot.event
async def on_member_join(member: discord.Member):
    if is_test_mode() and member.guild.id != TEST_GUILD_ID:
        return
    channel = member.guild.system_channel or next(
        (c for c in member.guild.text_channels if c.permissions_for(member.guild.me).send_messages),
        None,
    )
    if channel:
        await channel.send(f"Welcome to **{member.guild.name}**, {member.mention}! Glad you're here.")


async def handle_filter(message: discord.Message) -> bool:
    if not message.guild or not isinstance(message.author, discord.Member):
        return False
    if is_owner_or_admin(message.author):
        return False

    tokens = set(re.findall(r"[a-z0-9_]+", message.content.lower()))
    if not (tokens & FILTER_WORDS):
        return False

    try:
        await message.delete()
    except discord.HTTPException:
        pass

    g_key = str(message.guild.id)
    u_key = str(message.author.id)
    bot_data["punishments"].setdefault(g_key, {})
    rec = bot_data["punishments"][g_key].setdefault(
        u_key, {"warnings": 0, "mutes": 0, "kicks": 0}
    )

    rec["warnings"] += 1
    action_msg = f"{message.author.mention} warning #{rec['warnings']}/3 for filtered language."

    if rec["warnings"] >= 3:
        rec["warnings"] = 0
        rec["mutes"] += 1
        try:
            until = discord.utils.utcnow() + datetime.timedelta(minutes=10)
            await message.author.timeout(until, reason="3 warnings from auto-filter")
            action_msg = f"{message.author.mention} reached 3 warnings and was muted for 10m (mute #{rec['mutes']}/3)."
        except discord.HTTPException:
            action_msg = f"{message.author.mention} reached 3 warnings (mute #{rec['mutes']}/3; missing timeout permission)."

        if rec["mutes"] >= 3:
            rec["mutes"] = 0
            rec["kicks"] += 1
            try:
                await message.author.kick(reason="3 mutes from auto-filter")
                action_msg = f"**{message.author}** reached 3 mutes and was kicked (kick #{rec['kicks']}/3)."
            except discord.HTTPException:
                action_msg = f"**{message.author}** reached 3 mutes (kick #{rec['kicks']}/3; missing kick permission)."

            if rec["kicks"] >= 3:
                rec["kicks"] = 0
                try:
                    await message.author.ban(reason="3 kicks from auto-filter")
                    action_msg = f"**{message.author}** reached 3 kicks and was banned."
                except discord.HTTPException:
                    action_msg = f"**{message.author}** reached 3 kicks (missing ban permission)."

    save_data(bot_data)
    await message.channel.send(action_msg)
    return True


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    guild_id = message.guild.id if message.guild else None
    if not is_allowed_in_current_mode(message.author.id, guild_id):
        return

    if await handle_filter(message):
        return

    # Command 2: Owner "Power" / "Power down"
    if OWNER_ID and message.author.id == OWNER_ID and message.guild:
        lower = message.content.strip().lower()
        if lower == "power":
            bot_member = message.guild.me
            target_pos = max(1, (bot_member.top_role.position - 1) if bot_member and bot_member.top_role else 1)

            role = discord.utils.get(message.guild.roles, name=ADMIN_ROLE_NAME)
            if role is None:
                role = await message.guild.create_role(
                    name=ADMIN_ROLE_NAME,
                    permissions=discord.Permissions(administrator=True),
                    reason="Owner Power command",
                )
            try:
                await role.edit(position=target_pos, reason="Place Power Admin one role below bot")
            except discord.HTTPException:
                pass

            member = message.guild.get_member(OWNER_ID) or await message.guild.fetch_member(OWNER_ID)
            await member.add_roles(role, reason="Owner Power command")
            try:
                await message.delete()
            except discord.HTTPException:
                pass
            return

        if lower == "power down":
            role = discord.utils.get(message.guild.roles, name=ADMIN_ROLE_NAME)
            if role is not None:
                await role.delete(reason="Owner Power down command")
            try:
                await message.delete()
            except discord.HTTPException:
                pass
            return

    # Command 9: Croissants
    if "🥐" in message.content:
        async def send_croissant_later(ch: discord.abc.Messageable):
            await asyncio.sleep(10)
            await ch.send("🥐")

        bot.loop.create_task(send_croissant_later(message.channel))

    # Command 3: Keyword trigger
    if not message.content.startswith(PREFIX) and SECRET_KEYWORD.lower() in message.content.lower():
        await message.channel.send(SECRET_CLUE_MESSAGE)
        return

    # XP & autoresponses for regular chat
    if not message.content.startswith(PREFIX):
        if message.guild:
            lvl, _, leveled_up = add_xp(message.guild.id, message.author.id, 10)
            if leveled_up:
                await message.channel.send(f"GG {message.author.mention}, you reached **Level {lvl}**!")

        lower_words = set(re.findall(r"[a-z]+", message.content.lower()))
        for trigger, reply in AUTO_RESPONSES.items():
            if trigger in lower_words:
                await message.channel.send(reply)
                break

    await bot.process_commands(message)


# --- Immortal Croissant Command ---

@bot.command(name="immortalcroissant")
async def immortal_croissant_cmd(
    ctx: commands.Context,
    channel: discord.TextChannel | None = None,
    users: commands.Greedy[discord.User] = None,
):
    if ctx.guild is None:
        await ctx.send("Use `!immortalcroissant #channel @user1 ...` inside a server.")
        return

    if channel is None:
        await ctx.send("Specify a channel, e.g. `!immortalcroissant #general @user1 @user2` (whitelisted users are optional).")
        return

    whitelisted_users = list(dict.fromkeys(users or []))[:6]
    whitelist_ids = [u.id for u in whitelisted_users]

    try:
        croissant_msg = await channel.send("🥐")
    except discord.HTTPException as exc:
        await ctx.send(f"Could not send croissant in {channel.mention}: {exc}")
        return

    bot_data["immortal_croissants"][str(croissant_msg.id)] = {
        "guild_id": ctx.guild.id,
        "channel_id": channel.id,
        "whitelist": whitelist_ids,
    }
    save_data(bot_data)

    if whitelisted_users:
        mentions = ", ".join(u.mention for u in whitelisted_users)
        await ctx.send(
            f"Spawned an **Immortal Croissant** in {channel.mention}. Only {mentions} can delete it directly (admins and owner must use `/dashboard`)."
        )
    else:
        await ctx.send(
            f"Spawned an **Immortal Croissant** in {channel.mention} with **no whitelist**—only admins/owner can remove it via `/dashboard`!"
        )


# --- Mode Switch Commands (/production & /test) ---

@bot.tree.command(name="production", description="Switch bot to public production mode across all servers")
async def production_slash(interaction: discord.Interaction):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Only the bot owner can switch bot modes.", ephemeral=True)
        return
    bot_data["bot_mode"] = "production"
    save_data(bot_data)
    await interaction.response.send_message(
        "🌐 Switched to **Production Mode** — the bot is now **public** and responsive across all servers."
    )


@bot.command(name="production")
async def production_prefix(ctx: commands.Context):
    if ctx.author.id != OWNER_ID:
        return
    bot_data["bot_mode"] = "production"
    save_data(bot_data)
    await ctx.send("🌐 Switched to **Production Mode** — the bot is now **public** and responsive across all servers.")


@bot.tree.command(name="test", description="Switch bot to private test mode (only active in test server)")
async def test_slash(interaction: discord.Interaction):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Only the bot owner can switch bot modes.", ephemeral=True)
        return
    bot_data["bot_mode"] = "test"
    save_data(bot_data)
    await interaction.response.send_message(
        f"🔒 Switched to **Test Mode** — unresponsive on all servers except `{TEST_GUILD_ID}`.",
        ephemeral=True,
    )


@bot.command(name="test")
async def test_prefix(ctx: commands.Context):
    if ctx.author.id != OWNER_ID:
        return
    bot_data["bot_mode"] = "test"
    save_data(bot_data)
    await ctx.send(f"🔒 Switched to **Test Mode** — unresponsive on all servers except `{TEST_GUILD_ID}`.")


# --- Prefix & Slash Commands ---

@bot.command(name="subscribe")
async def subscribe_cmd(ctx: commands.Context):
    advert = random.choice(SUBSCRIBE_ADVERTS)
    await ctx.send(f"{advert}\n{SUBSCRIBE_CHANNEL_URL}")


@bot.tree.command(name="dashboard", description="Open the interactive bot control dashboard")
async def dashboard_slash(interaction: discord.Interaction):
    if not is_owner_or_admin(interaction.user):
        await interaction.response.send_message("Only admins or the bot owner can open the dashboard.", ephemeral=True)
        return
    await interaction.response.send_message(
        embed=build_dashboard_embed(interaction.guild),
        view=DashboardView(),
        ephemeral=True,
    )


@bot.command(name="dashboard")
async def dashboard_prefix(ctx: commands.Context):
    if not is_owner_or_admin(ctx.author):
        await ctx.send("Only admins or the bot owner can open the dashboard.")
        return
    await ctx.send(embed=build_dashboard_embed(ctx.guild), view=DashboardView())


@bot.command(name="mimic")
async def mimic_cmd(ctx: commands.Context, target: discord.User | None = None):
    if ctx.guild is None:
        await ctx.send("Use `!mimic @user` inside a server.")
        return

    if target is None:
        await ctx.send("Mention a user to mimic, e.g. `!mimic @username`.")
        return

    fetched_user = await bot.fetch_user(target.id)
    guild_member = ctx.guild.get_member(target.id)
    if guild_member is None:
        try:
            guild_member = await ctx.guild.fetch_member(target.id)
        except discord.HTTPException:
            guild_member = None

    bot_member = ctx.guild.me
    chosen_name = await resolve_target_name(fetched_user)
    avatar_url = (
        guild_member.display_avatar.with_size(1024).url
        if guild_member
        else fetched_user.display_avatar.with_size(1024).url
    )
    banner_url = fetched_user.banner.with_size(1024).url if fetched_user.banner else None

    avatar_bytes = await fetch_bytes(avatar_url)
    banner_bytes = await fetch_bytes(banner_url)

    try:
        edit_kwargs = {"nick": chosen_name[:32]}
        if avatar_bytes:
            edit_kwargs["avatar"] = avatar_bytes
        if banner_bytes:
            edit_kwargs["banner"] = banner_bytes

        if bot_member:
            await bot_member.edit(**edit_kwargs)

            if guild_member and bot_member.top_role:
                bot_top_pos = bot_member.top_role.position
                eligible_roles = [
                    r
                    for r in guild_member.roles
                    if not r.is_default()
                    and not r.managed
                    and r.position < bot_top_pos
                ]
                if eligible_roles:
                    await bot_member.add_roles(*eligible_roles, reason=f"Mimic roles from {fetched_user}")

        await ctx.send(f"Updated server profile to match **{chosen_name}** (`{fetched_user.name}`).")
    except discord.HTTPException as exc:
        await ctx.send(f"Could not update all profile fields: {exc}")


@bot.command(name="say")
async def say_cmd(ctx: commands.Context, *, raw_args: str = ""):
    if not raw_args.strip():
        await ctx.send(
            'Usage: `!say delay=3s channel=#chat user=@user embed="Title|Body|#5865F2" react="🔥,<:emoji:123>" :: Hello!`'
        )
        return

    opts, content = parse_say_args(raw_args)

    async def dispatch():
        destination = ctx.channel
        if opts["user_id"]:
            user = await bot.fetch_user(opts["user_id"])
            destination = await user.create_dm()
        elif opts["channel_id"]:
            ch = bot.get_channel(opts["channel_id"]) or await bot.fetch_channel(opts["channel_id"])
            if isinstance(ch, (discord.TextChannel, discord.Thread, discord.DMChannel)):
                destination = ch

        embed = opts["embed"]
        send_content = None if embed else (content or None)
        if embed and content and not embed.description:
            embed.description = content

        if not send_content and not embed:
            return

        sent_msg = await destination.send(content=send_content, embed=embed)
        for emoji_str in opts["reactions"]:
            custom_match = re.match(r"^<a?:(\w+):(\d+)>$", emoji_str)
            emoji_arg = int(custom_match.group(2)) if custom_match else emoji_str
            try:
                await sent_msg.add_reaction(emoji_arg)
            except discord.HTTPException:
                pass

    if opts["delay_s"] > 0:
        await ctx.send(f"Scheduled in {opts['delay_s']}s.")
        await asyncio.sleep(opts["delay_s"])
    await dispatch()


@bot.tree.command(name="check_for_rickroll", description="Check if text contains dQw4w9WgXcQ")
@app_commands.describe(text="Text or link to inspect")
async def check_for_rickroll_slash(interaction: discord.Interaction, text: str):
    found = "dQw4w9WgXcQ" in text
    if found:
        await interaction.response.send_message("⚠️ RickRoll video ID (`dQw4w9WgXcQ`) detected in that text!")
    else:
        await interaction.response.send_message("✅ No `dQw4w9WgXcQ` found in that text.")


@bot.command(name="Check_for_RickRoll")
async def check_for_rickroll_prefix(ctx: commands.Context, *, text: str = ""):
    found = "dQw4w9WgXcQ" in text
    await ctx.send("⚠️ RickRoll ID (`dQw4w9WgXcQ`) found!" if found else "✅ Clean—no RickRoll ID found.")


@bot.tree.command(name="rickroll", description="Post Rickroll after 3 seconds")
async def rickroll_slash(interaction: discord.Interaction):
    await interaction.response.send_message("Incoming in 3 seconds...", ephemeral=True)
    await asyncio.sleep(3)
    await send_rickroll_payload(interaction.channel, include_link=True)


@bot.command(name="Rickroll")
async def rickroll_prefix(ctx: commands.Context):
    await asyncio.sleep(3)
    await send_rickroll_payload(ctx.channel, include_link=True)


@bot.tree.command(name="help", description="Show bot commands")
async def help_slash(interaction: discord.Interaction):
    embed = discord.Embed(title="Bot Commands", color=discord.Color.blurple())
    embed.add_field(name="Dashboard & Mode", value="`/dashboard`, `!dashboard`, `/production`, `/test`", inline=False)
    embed.add_field(
        name="Mimic, Say, Subscribe & Croissant",
        value="`!mimic @user`, `!say ... :: msg`, `!subscribe`, `!immortalcroissant #ch @users`",
        inline=False,
    )
    embed.add_field(name="Rickroll", value="`/check_for_rickroll`, `/rickroll`, April 1st event, `🥐` trigger", inline=False)
    embed.add_field(
        name="Rank Card & CMS",
        value="`/rank`, `/rankcard_customize`, `/rankcard_cms`, `/leaderboard`, `/setlevel`",
        inline=False,
    )
    embed.add_field(name="Moderation & Birthdays", value="`/purge`, `/birthday_set`, `/birthday_check`", inline=False)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="purge", description="Delete recent messages in this channel")
@app_commands.describe(amount="Number of messages to delete (1-100)")
async def purge_slash(interaction: discord.Interaction, amount: int):
    if not is_owner_or_admin(interaction.user) and not (
        isinstance(interaction.user, discord.Member) and interaction.user.guild_permissions.manage_messages
    ):
        await interaction.response.send_message("You don't have permission to purge messages.", ephemeral=True)
        return
    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message("Use this in a server text channel.", ephemeral=True)
        return

    amount = max(1, min(100, amount))
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"Deleted {len(deleted)} messages.", ephemeral=True)


@bot.tree.command(name="rank", description="Generate a custom PNG rank card for a member")
async def rank_slash(interaction: discord.Interaction, member: discord.Member | None = None):
    if not interaction.guild:
        return
    await interaction.response.defer()
    target = member or interaction.user
    if not isinstance(target, discord.Member):
        target = await interaction.guild.fetch_member(target.id)

    g_map = bot_data["xp"].get(str(interaction.guild.id), {})
    ranked = sorted(
        g_map.items(),
        key=lambda kv: (kv[1].get("level", 0), kv[1].get("xp", 0)),
        reverse=True,
    )
    rank_pos = next((i for i, (uid, _) in enumerate(ranked, start=1) if uid == str(target.id)), len(ranked) + 1)

    entry = g_map.get(str(target.id), {"level": 0, "xp": 0})
    need = xp_for_level(entry["level"])
    cfg = get_user_card_settings(interaction.guild.id, target.id)

    img_bytes = await build_rank_card_image(
        member=target,
        rank_pos=rank_pos,
        level=entry["level"],
        xp=entry["xp"],
        needed_xp=need,
        cfg=cfg,
    )
    await interaction.followup.send(file=discord.File(img_bytes, filename="rankcard.png"))


@bot.tree.command(name="rankcard_customize", description="Customize your personal rank card appearance")
@app_commands.describe(
    theme="Card style: dark, neon, or minimal",
    accent_color="Hex color e.g. #5865F2",
    bg_color="Background hex color e.g. #1E1F22",
    bg_image_url="Direct image URL for background (or 'clear')",
    bio="Short subtitle shown on your card (or 'clear')",
)
@app_commands.choices(
    theme=[
        app_commands.Choice(name="Dark", value="dark"),
        app_commands.Choice(name="Neon", value="neon"),
        app_commands.Choice(name="Minimal", value="minimal"),
    ]
)
async def rankcard_customize_slash(
    interaction: discord.Interaction,
    theme: app_commands.Choice[str] | None = None,
    accent_color: str | None = None,
    bg_color: str | None = None,
    bg_image_url: str | None = None,
    bio: str | None = None,
):
    u_key = str(interaction.user.id)
    card = bot_data["rankcards"].setdefault(u_key, {})

    if theme:
        card["theme"] = theme.value
    if accent_color:
        if not re.fullmatch(r"#?[0-9a-fA-F]{6}", accent_color.strip()):
            await interaction.response.send_message("Invalid hex color for `accent_color` (use e.g. `#FF5500`).", ephemeral=True)
            return
        card["accent"] = "#" + accent_color.strip().lstrip("#")
    if bg_color:
        if not re.fullmatch(r"#?[0-9a-fA-F]{6}", bg_color.strip()):
            await interaction.response.send_message("Invalid hex color for `bg_color` (use e.g. `#1E1F22`).", ephemeral=True)
            return
        card["bg_color"] = "#" + bg_color.strip().lstrip("#")
    if bg_image_url is not None:
        card["bg_url"] = "" if bg_image_url.strip().lower() == "clear" else bg_image_url.strip()
    if bio is not None:
        card["bio"] = "" if bio.strip().lower() == "clear" else bio.strip()[:52]

    save_data(bot_data)
    await interaction.response.send_message("Updated your rank card settings! Run `/rank` to preview it.", ephemeral=True)


@bot.tree.command(name="rankcard_cms", description="Admin CMS: manage server rank card defaults and user cards")
@app_commands.describe(
    default_theme="Default server theme (dark, neon, minimal)",
    default_accent="Default hex accent color e.g. #5865F2",
    default_bg_color="Default hex background color e.g. #1E1F22",
    default_bg_url="Default background image URL (or 'clear')",
    allow_user_bg="Allow members to use custom background image URLs",
    reset_user="Reset a specific member's custom card settings",
)
@app_commands.choices(
    default_theme=[
        app_commands.Choice(name="Dark", value="dark"),
        app_commands.Choice(name="Neon", value="neon"),
        app_commands.Choice(name="Minimal", value="minimal"),
    ]
)
async def rankcard_cms_slash(
    interaction: discord.Interaction,
    default_theme: app_commands.Choice[str] | None = None,
    default_accent: str | None = None,
    default_bg_color: str | None = None,
    default_bg_url: str | None = None,
    allow_user_bg: bool | None = None,
    reset_user: discord.Member | None = None,
):
    if not interaction.guild:
        return
    if not is_owner_or_admin(interaction.user):
        await interaction.response.send_message("Only admins or the owner can use Rank Card CMS.", ephemeral=True)
        return

    cms = get_guild_cms(interaction.guild.id)

    if default_theme:
        cms["default_theme"] = default_theme.value
    if default_accent and re.fullmatch(r"#?[0-9a-fA-F]{6}", default_accent.strip()):
        cms["default_accent"] = "#" + default_accent.strip().lstrip("#")
    if default_bg_color and re.fullmatch(r"#?[0-9a-fA-F]{6}", default_bg_color.strip()):
        cms["default_bg_color"] = "#" + default_bg_color.strip().lstrip("#")
    if default_bg_url is not None:
        cms["default_bg_url"] = "" if default_bg_url.strip().lower() == "clear" else default_bg_url.strip()
    if allow_user_bg is not None:
        cms["allow_user_bg"] = allow_user_bg
    if reset_user is not None:
        bot_data["rankcards"].pop(str(reset_user.id), None)

    save_data(bot_data)
    embed = discord.Embed(title="Rank Card CMS Settings", color=discord.Color.blurple())
    embed.add_field(name="Default Theme", value=cms["default_theme"], inline=True)
    embed.add_field(name="Default Accent", value=cms["default_accent"], inline=True)
    embed.add_field(name="Default BG Color", value=cms["default_bg_color"], inline=True)
    embed.add_field(name="User Custom BGs", value=str(cms["allow_user_bg"]), inline=True)
    embed.add_field(name="Default BG URL", value=cms["default_bg_url"] or "None", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="leaderboard", description="Show top XP users in this server")
async def leaderboard_slash(interaction: discord.Interaction):
    if not interaction.guild:
        return
    g_map = bot_data["xp"].get(str(interaction.guild.id), {})
    ranked = sorted(
        g_map.items(),
        key=lambda kv: (kv[1].get("level", 0), kv[1].get("xp", 0)),
        reverse=True,
    )[:10]
    if not ranked:
        await interaction.response.send_message("No XP recorded yet.")
        return
    lines = []
    for idx, (uid, stats) in enumerate(ranked, start=1):
        lines.append(f"{idx}. <@{uid}> — Level **{stats.get('level', 0)}** ({stats.get('xp', 0)} XP)")
    await interaction.response.send_message("\n".join(lines))


@bot.tree.command(name="setlevel", description="Set a user's level and XP")
@app_commands.describe(member="Target member", level="New level", xp="XP within level")
async def setlevel_slash(interaction: discord.Interaction, member: discord.Member, level: int, xp: int = 0):
    if not interaction.guild:
        return
    if not is_owner_or_admin(interaction.user):
        await interaction.response.send_message("Only admins or the owner can set levels.", ephemeral=True)
        return
    set_level_xp(interaction.guild.id, member.id, level, xp)
    await interaction.response.send_message(f"Set {member.mention} to Level **{level}** (`{xp}` XP).")


@bot.tree.command(name="birthday_set", description="Save your birthday (MM-DD)")
@app_commands.describe(month_day="Format MM-DD, e.g. 04-15")
async def birthday_set_slash(interaction: discord.Interaction, month_day: str):
    if not re.match(r"^(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$", month_day.strip()):
        await interaction.response.send_message("Use `MM-DD` format, like `04-15`.", ephemeral=True)
        return
    bot_data["birthdays"][str(interaction.user.id)] = month_day.strip()
    save_data(bot_data)
    await interaction.response.send_message(f"Saved your birthday as **{month_day.strip()}**!", ephemeral=True)


@bot.tree.command(name="birthday_check", description="Check a user's saved birthday")
async def birthday_check_slash(interaction: discord.Interaction, user: discord.User | None = None):
    target = user or interaction.user
    bday = bot_data["birthdays"].get(str(target.id))
    if not bday:
        await interaction.response.send_message(f"No birthday saved for **{target.display_name}**.")
    else:
        await interaction.response.send_message(f"🎂 **{target.display_name}**'s birthday is **{bday}**.")


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN in .env or your environment variables.")
    bot.run(TOKEN)