import discord
from discord import app_commands
from discord.ext import commands
import time
from datetime import timedelta
from discord.utils import utcnow
from typing import Literal
import math
from utils import create_embed

class PaginationView(discord.ui.View):
    def __init__(self, user: discord.Member, rezultate: list, avg_rating: float, counts: dict, rank: str):
        super().__init__(timeout=120)
        self.user = user
        self.rezultate = rezultate
        self.avg_rating = avg_rating
        self.counts = counts
        self.rank = rank
        self.current_page = 1
        self.per_page = 10
        self.max_pages = math.ceil(len(rezultate) / self.per_page)
        self.update_buttons()

    def update_buttons(self):
        self.prev_button.disabled = self.current_page == 1
        self.next_button.disabled = self.current_page == self.max_pages

    def create_current_embed(self):
        descriere = f"🏆 **Locul pe server: {self.rank}**\n📈 **Rating: {self.avg_rating} / 5.0** ({len(self.rezultate)} review-uri)\n📊 **Statistică:** 1⭐: {self.counts[1]} | 2⭐: {self.counts[2]} | 3⭐: {self.counts[3]} | 4⭐: {self.counts[4]} | 5⭐: {self.counts[5]}\n\n"
        start_idx = (self.current_page - 1) * self.per_page
        end_idx = start_idx + self.per_page
        for row in self.rezultate[start_idx:end_idx]:
            act_disp = row[1].capitalize() if row[1] else "N/A"
            descriere += f"**ID:** {row[0]} | **De la:** <@{row[4]}> | **{act_disp}** | {'⭐' * row[2]} | *{row[3]}*\n"
        return create_embed(f"Reputația lui {self.user.display_name} (Pagina {self.current_page}/{self.max_pages})", descriere, discord.Color.gold())

    @discord.ui.button(label="Înapoi", style=discord.ButtonStyle.primary, custom_id="prev")
    async def prev_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page -= 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.create_current_embed(), view=self)

    @discord.ui.button(label="Înainte", style=discord.ButtonStyle.primary, custom_id="next")
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page += 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.create_current_embed(), view=self)

class ReviewsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="top", description="Afișează topul bișnițarilor de pe server")
    async def top(self, interaction: discord.Interaction):
        async with self.bot.db.execute("SELECT user_id, AVG(stele) as medie, COUNT(id) as total FROM review GROUP BY user_id HAVING total > 0 ORDER BY medie DESC, total DESC LIMIT 10") as cursor:
            rezultate = await cursor.fetchall()
        
        if not rezultate:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Nu există niciun review înregistrat pe server.", discord.Color.red()))
        
        descriere = "".join([f"**{i}.** <@{rand[0]}> - **{round(rand[1], 1)}⭐** ({rand[2]} review-uri)\n" for i, rand in enumerate(rezultate, 1)])
        await interaction.response.send_message(embed=create_embed("🏆 Top Bișnițari", descriere, discord.Color.gold()))

    @app_commands.command(name="review", description="Adaugă un review pentru un utilizator")
    @app_commands.checks.cooldown(1, 60.0, key=lambda i: i.user.id)
    async def review(self, interaction: discord.Interaction, username: discord.Member, actiune: Literal['vanzare', 'cumparare'], stele: app_commands.Range[int, 1, 5], motiv: str):
        if interaction.user.id == username.id:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Nu poți lăsa un review propriului cont.", discord.Color.red()), ephemeral=True)

        now = utcnow()
        timp_curent = time.time()
        
        if interaction.user.created_at > now - timedelta(days=7):
            return await interaction.response.send_message(embed=create_embed("Eroare", "Contul tău trebuie să aibă cel puțin 7 zile vechime.", discord.Color.red()), ephemeral=True)
        if interaction.user.joined_at and interaction.user.joined_at > now - timedelta(hours=24):
            return await interaction.response.send_message(embed=create_embed("Eroare", "Trebuie să fii pe server de cel puțin 24 de ore.", discord.Color.red()), ephemeral=True)
            
        if len(motiv) < 10:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Motivul trebuie să conțină minimum 10 caractere.", discord.Color.red()), ephemeral=True)
            
        async with self.bot.db.execute("SELECT timestamp FROM review WHERE giver_id = ? AND user_id = ? ORDER BY timestamp DESC LIMIT 1", (interaction.user.id, username.id)) as cursor:
            ultimul_review = await cursor.fetchone()
        
        if ultimul_review and ultimul_review[0]:
            timp_ramas = 86400 - (timp_curent - ultimul_review[0])
            if timp_ramas > 0:
                ore = int(timp_ramas // 3600)
                minute = int((timp_ramas % 3600) // 60)
                return await interaction.response.send_message(embed=create_embed("Eroare", f"Poți lăsa un nou review acestui utilizator peste {ore} ore și {minute} minute.", discord.Color.red()), ephemeral=True)
        
        await self.bot.db.execute("INSERT INTO review (user_id, actiune, stele, motiv, giver_id, timestamp) VALUES (?, ?, ?, ?, ?, ?)", (username.id, actiune, stele, motiv, interaction.user.id, timp_curent))
        await self.bot.db.commit()
        await interaction.response.send_message(embed=create_embed("Review Adăugat", f"**Către:** {username.mention}\n**De la:** {interaction.user.mention}\n**Acțiune:** {actiune.capitalize()}\n**Nota:** {'⭐' * stele}\n**Motiv:** {motiv}", discord.Color.blue()))
        
        async with self.bot.db.execute("SELECT log_channel_id FROM server_config WHERE guild_id = ?", (interaction.guild_id,)) as cursor:
            log_chan_row = await cursor.fetchone()
        if log_chan_row and log_chan_row[0]:
            log_channel = interaction.guild.get_channel(log_chan_row[0])
            if log_channel:
                await log_channel.send(embed=create_embed("📥 Review Stocat", f"**De la:** {interaction.user.mention}\n**Către:** {username.mention}\n**Acțiune:** {actiune.capitalize()}\n**Nota:** {'⭐' * stele}\n**Motiv:** {motiv}", discord.Color.green()))

        try:
            await username.send(embed=create_embed("🌟 Review Nou Primit", f"Ai primit un review nou pe serverul **{interaction.guild.name}**!\n\n**De la:** {interaction.user.mention}\n**Acțiune:** {actiune.capitalize()}\n**Nota:** {'⭐' * stele}\n**Motiv:** {motiv}", discord.Color.gold()))
        except discord.Forbidden:
            pass

    @app_commands.command(name="check", description="Afișează reputația unui utilizator")
    async def check(self, interaction: discord.Interaction, user: discord.Member):
        async with self.bot.db.execute("SELECT id, actiune, stele, motiv, giver_id FROM review WHERE user_id = ? ORDER BY id DESC", (user.id,)) as cursor:
            rezultate = await cursor.fetchall()
        
        if not rezultate:
            return await interaction.response.send_message(embed=create_embed("Fără Review-uri", f"{user.mention} nu are niciun review înregistrat.", discord.Color.red()))
        
        async with self.bot.db.execute("SELECT user_id FROM review GROUP BY user_id HAVING COUNT(id) > 0 ORDER BY AVG(stele) DESC, COUNT(id) DESC") as cursor:
            top_users = [row[0] for row in await cursor.fetchall()]
        
        loc_clasament = "N/A"
        if user.id in top_users:
            loc_clasament = f"#{top_users.index(user.id) + 1}"

        total_reviews = len(rezultate)
        average_rating = round(sum(row[2] for row in rezultate) / total_reviews, 1)
        counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for row in rezultate: counts[row[2]] += 1
        
        if total_reviews <= 10:
            descriere = f"🏆 **Locul pe server: {loc_clasament}**\n📈 **Rating: {average_rating} / 5.0** ({total_reviews} review-uri)\n📊 **Statistică:** 1⭐: {counts[1]} | 2⭐: {counts[2]} | 3⭐: {counts[3]} | 4⭐: {counts[4]} | 5⭐: {counts[5]}\n\n"
            for row in rezultate:
                act_disp = row[1].capitalize() if row[1] else "N/A"
                descriere += f"**ID:** {row[0]} | **De la:** <@{row[4]}> | **{act_disp}** | {'⭐' * row[2]} | *{row[3]}*\n"
            await interaction.response.send_message(embed=create_embed(f"Reputația lui {user.display_name}", descriere, discord.Color.gold()))
        else:
            view = PaginationView(user, rezultate, average_rating, counts, loc_clasament)
            await interaction.response.send_message(embed=view.create_current_embed(), view=view)

    @app_commands.command(name="remove", description="Șterge un review (Necesită rol de admin)")
    async def remove(self, interaction: discord.Interaction, username: discord.Member, id_review: int, motiv: str):
        if len(motiv) < 10:
            return await interaction.response.send_message(embed=create_embed("Eroare", "Motivul trebuie să conțină minimum 10 caractere.", discord.Color.red()), ephemeral=True)
            
        async with self.bot.db.execute("SELECT role_id FROM admin_roles WHERE guild_id = ?", (interaction.guild_id,)) as cursor:
            roluri_admin = [r[0] for r in await cursor.fetchall()]
        
        if not interaction.permissions.administrator and not any(role.id in roluri_admin for role in interaction.user.roles):
            return await interaction.response.send_message(embed=create_embed("Acces Respins", "Nu ai permisiunea de a folosi această comandă.", discord.Color.red()), ephemeral=True)

        async with self.bot.db.execute("DELETE FROM review WHERE id = ? AND user_id = ?", (id_review, username.id)) as cursor:
            if cursor.rowcount == 0:
                 return await interaction.response.send_message(embed=create_embed("Eroare", f"Review-ul cu ID **{id_review}** nu a fost găsit pentru {username.mention}.", discord.Color.red()), ephemeral=True)
             
        await self.bot.db.commit()
        await interaction.response.send_message(embed=create_embed("Review Șters", f"Review-ul cu ID **{id_review}** pentru {username.mention} a fost șters.\n**Motiv:** {motiv}", discord.Color.green()))

        async with self.bot.db.execute("SELECT log_channel_id FROM server_config WHERE guild_id = ?", (interaction.guild_id,)) as cursor:
            log_chan_row = await cursor.fetchone()
        if log_chan_row and log_chan_row[0]:
            log_channel = interaction.guild.get_channel(log_chan_row[0])
            if log_channel:
                await log_channel.send(embed=create_embed("🗑️ Review Șters", f"**ID:** {id_review}\n**Către:** {username.mention}\n**Șters de:** {interaction.user.mention}\n**Motiv:** {motiv}", discord.Color.red()))

async def setup(bot):
    await bot.add_cog(ReviewsCog(bot))