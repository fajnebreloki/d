import discord
from discord import app_commands
from discord.ext import commands
import time
import random

TOKEN = "MTQwOTQ4NDE0NDE0NDAyMzYzNA.Gfo5Z2.E28hP8CNwjnXNMJeBPOSwRhQ1ixq4Tf_7dWOb0"

COOLDOWN = 15 * 60  # 15 minut in seconds
last_used = {}  # user_id: timestamp
OWNER_ID = 123456789012345678  # <- Your Discord ID, bypass cooldown

# --- Load accounts from file ---
def get_account(game):
    try:
        with open(f"{game}.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines:
            return None
        return random.choice(lines)
    except FileNotFoundError:
        return None

# --- Bot initialization ---
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Logged in as {bot.user}")

# --- Slash command ---
@bot.tree.command(name="gen", description="Wygeneruj konto do gry")
@app_commands.describe(game="Wybierz grę: fortnite")
async def gen(interaction: discord.Interaction, game: str):
    user_id = interaction.user.id
    now = time.time()

    if game.lower() not in ["fortnite", "valorant"]:
        await interaction.response.send_message("❌ Dostępne tylko gry: fortnite.", ephemeral=True)
        return

    # Cooldown check (skip for owner)
    if user_id != OWNER_ID and user_id in last_used and now - last_used[user_id] < COOLDOWN:
        remaining = int((COOLDOWN - (now - last_used[user_id])) // 60)
        await interaction.response.send_message(f"⏳ Mozesz generowac za{remaining} minutes.", ephemeral=True)
        return

    account = get_account(game.lower())
    if not account:
        await interaction.response.send_message("❌ Brak dostępnych kont w pliku.", ephemeral=True)
        return

    # Random hype emoji
    hype = random.choice(["🎉", "🚀", "🎮", "🔥", "✨"])

    # Send DM
    try:
        await interaction.user.send(f"{hype} {game.capitalize()} Konto:\n||{account}||")
        await interaction.response.send_message(f"✅ Wygenerowano konto fortnite sprawdz wiadomosc prywatną! {hype}")
        last_used[user_id] = now
        print(f"[LOG] {interaction.user} wygenerowane konto: {account}")
    except discord.Forbidden:
        await interaction.response.send_message("❌ Nie mogę wysłać Ci wiadomości prywatnej! Włącz wiadomości prywatne.", ephemeral=True)

bot.run(TOKEN)
