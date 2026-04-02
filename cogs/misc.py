import discord
from discord import app_commands
from discord.ext import commands
from utils import create_embed

class MiscCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Afișează toate comenzile botului")
    async def help_cmd(self, interaction: discord.Interaction):
        embed = create_embed("Meniu Ajutor", "", discord.Color.purple())
        embed.add_field(name="/review [user] [acțiune] [stele] [motiv]", value="Adaugă un review (minim 10 caractere).", inline=False)
        embed.add_field(name="/check [user]", value="Afișează reputația unui utilizator.", inline=False)
        embed.add_field(name="/top", value="Afișează topul bișnițarilor de pe server.", inline=False)
        embed.add_field(name="/propune [text]", value="Trimite o propunere pe server.", inline=False)
        embed.add_field(name="/configure [rol]", value="Adaugă un rol cu permisiuni de admin.", inline=False)
        embed.add_field(name="/setlogchannel [canal]", value="Setează canalul pentru log-uri.", inline=False)
        embed.add_field(name="/admins", value="Afișează rolurile de admin configurate.", inline=False)
        embed.add_field(name="/remove [user] [id_review] [motiv]", value="Șterge un review (necesită rol admin configurat).", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="propune", description="Trimite o propunere pe server")
    @app_commands.checks.cooldown(1, 60.0, key=lambda i: i.user.id)
    async def propune(self, interaction: discord.Interaction, text: str):
        if len(text) < 10:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Propunerea trebuie să conțină minimum 10 caractere.", discord.Color.red()), ephemeral=True)

        embed = discord.Embed(title="💡 Propunere Nouă", description=text, color=discord.Color.teal())
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url if interaction.user.display_avatar else None)
        embed.set_footer(text="Votați folosind reacțiile de mai jos!")

        await interaction.response.send_message(embed=embed)
        mesaj = await interaction.original_response()
        
        await mesaj.add_reaction("✅")
        await mesaj.add_reaction("❌")

async def setup(bot):
    await bot.add_cog(MiscCog(bot))