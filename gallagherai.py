from janitor_client import get_response
from dotenv import load_dotenv
from discord.ext import commands
import discord
import os
import asyncio
import random

bot_enabled = True
bots_talking = False
group_chat_mode = False

PARTICIPATING_BOTS = {
    1483953540006285433,  # mir
    1483708125432385556,  # fg
}

env_file = os.getenv("ENV_FILE", ".env")
print("Loading env file:", env_file)
load_dotenv(env_file)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
print("FG KEY LOADED:", OPENROUTER_API_KEY)

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

# Add your allowed channel IDs here
allowed = os.getenv("ALLOWED_CHANNELS", "")
ALLOWED_CHANNELS = {x.strip() for x in allowed.split(",") if x.strip()}

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.command()
async def bots_on(ctx):
    global bots_talking
    bots_talking = True
    await ctx.send("Bot‑to‑bot mode **enabled**.")


@bot.command()
async def bots_off(ctx):
    global bots_talking
    bots_talking = False
    await ctx.send("Bot‑to‑bot mode **disabled**.")


@bot.event
async def on_message(message):
    channel_id = str(message.channel.id)

    # Ignore our own messages
    if message.author.id == bot.user.id:
        return

    # Always process commands first
    await bot.process_commands(message)

    # If bot is OFF, ignore everything except commands
    if not bot_enabled:
        return

    # If channel is not allowed, ignore
    if channel_id not in ALLOWED_CHANNELS:
        return

    # ------------------------------------------------
    # MULTI-BOT GROUP CHAT MODE (bots talk to each other)
    # ------------------------------------------------
    if group_chat_mode:

        # Only allow participating bots + humans
        if message.author.bot and message.author.id not in PARTICIPATING_BOTS:
            return

        # Natural pacing so bots don't instantly pile on
        await asyncio.sleep(random.uniform(1.0, 2.5))

        # Generate response
        response = get_response(message.channel.id, message.content)
        await message.channel.send(response)
        return

    # ------------------------------------------------
    # NORMAL MODE (HUMAN → BOT ONLY)
    # ------------------------------------------------
    if message.author.bot:
        # Ignore other bots unless group mode is on
        return

    # Natural pacing for realism
    await asyncio.sleep(random.uniform(0.8, 1.8))

    response = get_response(message.channel.id, message.content)
    await message.channel.send(response)


@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")


@bot.command()
async def on(ctx):
    global bot_enabled
    bot_enabled = True
    await ctx.send("Bot is now **ON** and responding.")


@bot.command()
async def off(ctx):
    global bot_enabled
    bot_enabled = False
    await ctx.send("Bot is now **OFF** and will ignore messages.")


@bot.command()
async def setprompt(ctx, *, new_prompt: str):
    global SYSTEM_PROMPT
    SYSTEM_PROMPT = new_prompt
    await ctx.send("System prompt updated.")


async def showprompt(ctx):
    await ctx.send(f"Current system prompt:\n```\n{SYSTEM_PROMPT}\n```")


@bot.command()
async def group_on(ctx):
    global group_chat_mode
    group_chat_mode = True
    await ctx.send("Multi‑bot group chat mode ENABLED.")


@bot.command()
async def group_off(ctx):
    global group_chat_mode
    group_chat_mode = False
    await ctx.send("Multi‑bot group chat mode DISABLED.")


print("Allowed channels:", ALLOWED_CHANNELS)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
