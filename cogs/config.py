import discord
from discord import app_commands
from discord.ext import commands
import aiosqlite
from utils import create_embed

class ConfigCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="configure", description="Adaugă un rol de admin")
    @app_commands.checks.has_permissions(administrator=True)
    async def configure(self, interaction: discord.Interaction, rol: discord.Role):
        try:
            await self.bot.db.execute("INSERT INTO admin_roles (guild_id, role_id) VALUES (?, ?)", (interaction.guild_id, rol.id))
            await self.bot.db.commit()
            await interaction.response.send_message(embed=create_embed("Succes", f"Rolul {rol.mention} a fost adăugat la permisiunile de administrator.", discord.Color.green()))
        except aiosqlite.IntegrityError:
            await interaction.response.send_message(embed=create_embed("Eroare", "Acest rol a fost deja adăugat.", discord.Color.red()), ephemeral=True)

    @app_commands.command(name="setlogchannel", description="Setează canalul pentru log-uri (Necesită Administrator)")
    @app_commands.checks.has_permissions(administrator=True)
    async def setlogchannel(self, interaction: discord.Interaction, canal: discord.TextChannel):
        await self.bot.db.execute("INSERT OR REPLACE INTO server_config (guild_id, log_channel_id) VALUES (?, ?)", (interaction.guild_id, canal.id))
        await self.bot.db.commit()
        await interaction.response.send_message(embed=create_embed("Succes", f"Canalul de log-uri a fost setat pe {canal.mention}.", discord.Color.green()))

    @app_commands.command(name="admins", description="Afișează rolurile de administrator")
    async def admins(self, interaction: discord.Interaction):
        async with self.bot.db.execute("SELECT role_id FROM admin_roles WHERE guild_id = ?", (interaction.guild_id,)) as cursor:
            roluri = await cursor.fetchall()
        if not roluri:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Niciun rol de admin nu a fost configurat.", discord.Color.red()))
        lista = "\n".join([f"<@&{r[0]}>" for r in roluri])
        await interaction.response.send_message(embed=create_embed("Roluri Admin Configurate", lista, discord.Color.blue()))

async def setup(bot):
    await bot.add_cog(ConfigCog(bot))