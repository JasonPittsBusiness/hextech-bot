import asyncio
import os
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

import database
import utils

load_dotenv()

bot_token = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=commands.DefaultHelpCommand(
        sort_commands=False, no_category="General", show_parameter_descriptions=False
    ),
)


async def post_release_notes():
    text = await asyncio.to_thread(Path("CHANGELOG.md").read_text, encoding="utf-8")
    changelog = utils.parse_changelog(text)
    if changelog is None:
        return
    version, notes = changelog
    if await database.get_bot_version() == version:
        return
    for _, channel_id in await database.get_subscribed_channels():
        channel = bot.get_channel(channel_id)
        if channel is not None:
            await channel.send(f"**Hextech Bot {version}**\n{notes}")
    await database.set_bot_version(version)


@bot.event
async def on_ready():
    await post_release_notes()


async def main():
    discord.utils.setup_logging()
    await database.init_db()
    await bot.load_extension("cogs.rank")
    await bot.load_extension("cogs.leaderboard")
    await bot.start(bot_token)


if __name__ == "__main__":
    asyncio.run(main())
