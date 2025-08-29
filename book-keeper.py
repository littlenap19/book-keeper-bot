import os
import re
import discord
from discord.ext import commands

# Load token safely from environment variable
TOKEN = os.getenv("DISCORD_TOKEN")

SOURCE_CHANNEL = "general"
PHOTO_CHANNEL = "photos"
LINK_CHANNEL = "links"
FILE_CHANNEL = "files"

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

URL_REGEX = re.compile(r'https?://\S+')

@bot.event
async def on_ready():
    print(f"✅ Bot logged in as {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.name != SOURCE_CHANNEL:
        return

    guild = message.guild
    photos_channel = discord.utils.get(guild.text_channels, name=PHOTO_CHANNEL)
    links_channel = discord.utils.get(guild.text_channels, name=LINK_CHANNEL)
    files_channel = discord.utils.get(guild.text_channels, name=FILE_CHANNEL)

    if message.attachments:
        for attachment in message.attachments:
            if attachment.filename.lower().endswith(("png", "jpg", "jpeg", "gif", "webp")):
                if photos_channel:
                    await photos_channel.send(
                        f"📷 From {message.author.mention} in {message.channel.mention} → [Jump to message]({message.jump_url})",
                        file=await attachment.to_file()
                    )
            else:
                if files_channel:
                    await files_channel.send(
                        f"📎 File from {message.author.mention} in {message.channel.mention}: `{attachment.filename}` → [Jump to message]({message.jump_url})",
                        file=await attachment.to_file()
                    )

    if re.search(URL_REGEX, message.content):
        if links_channel:
            await links_channel.send(
                f"🔗 Link from {message.author.mention} in {message.channel.mention}: {message.content}\n→ [Jump to message]({message.jump_url})"
            )

    await bot.process_commands(message)

bot.run(TOKEN)
