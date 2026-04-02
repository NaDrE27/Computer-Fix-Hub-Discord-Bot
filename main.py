import discord
from discord.ext import commands
from discord import app_commands
import aiosqlite
import os
import logging
from dotenv import load_dotenv
from utils import create_embed

load_dotenv()

logging.basicConfig(filename='bot_errors.log', level=logging.ERROR, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class TradeBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.default())
        self.db = None

    async def setup_hook(self):
        self.db = await aiosqlite.connect('trade.db')
        await self.init_db()
        self.tree.on_error = self.on_tree_error
        
        await self.load_extension("cogs.config")
        await self.load_extension("cogs.reviews")
        await self.load_extension("cogs.misc")
        
        await self.tree.sync()

    async def init_db(self):
        await self.db.execute("CREATE TABLE IF NOT EXISTS review (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, actiune TEXT, stele INTEGER, motiv TEXT, giver_id INTEGER, timestamp REAL)")
        try:
            await self.db.execute("ALTER TABLE review ADD COLUMN timestamp REAL")
        except aiosqlite.OperationalError:
            pass
        try:
            await self.db.execute("ALTER TABLE review ADD COLUMN actiune TEXT")
        except aiosqlite.OperationalError:
            pass
        await self.db.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON review(user_id)")
        await self.db.execute("CREATE INDEX IF NOT EXISTS idx_giver_id ON review(giver_id)")
        await self.db.execute("CREATE TABLE IF NOT EXISTS admin_roles (guild_id INTEGER, role_id INTEGER, PRIMARY KEY (guild_id, role_id))")
        await self.db.execute("CREATE TABLE IF NOT EXISTS server_config (guild_id INTEGER PRIMARY KEY, log_channel_id INTEGER)")
        await self.db.commit()

    async def close(self):
        if self.db:
            await self.db.close()
        await super().close()

    async def on_tree_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.errors.MissingPermissions):
            await interaction.response.send_message(embed=create_embed("Eroare", "Nu ai permisiunea necesară pentru a executa această comandă.", discord.Color.red()), ephemeral=True)
        elif isinstance(error, app_commands.errors.CommandOnCooldown):
            await interaction.response.send_message(embed=create_embed("Cooldown", f"Te rog să aștepți {int(error.retry_after)} secunde înainte de a folosi din nou comanda.", discord.Color.orange()), ephemeral=True)
        else:
            logging.error(f"Eroare la comanda {interaction.command.name if interaction.command else 'necunoscută'}", exc_info=error)
            if not interaction.response.is_done():
                await interaction.response.send_message(embed=create_embed("Eroare critică", "A apărut o eroare tehnică. A fost înregistrată în log-uri.", discord.Color.dark_red()), ephemeral=True)

bot = TradeBot()

@bot.event
async def on_ready():
    print(f'✅ Botul {bot.user} este ONLINE!')

if __name__ == "__main__":
    bot.run(os.getenv('DISCORD_TOKEN'))