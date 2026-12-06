import discord
from discord import app_commands
import asyncio
import os

TOKEN = os.environ.get("DISCORD_TOKEN") 
OWNER_IDS = [1518777903360507947, 1250995575932063878]
BOT_ROLE_NAME = "Bots"

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

    async def on_ready(self):
        print(f"Bot encendido como {self.user}")
        print("Esperando comandos...")

bot = MyBot()

@bot.tree.command(name="debug_rol", description="Muestra quiénes tienen el rol seleccionado.")
@app_commands.describe(rol="Elegí el rol para depurar")
async def debug_rol(interaction: discord.Interaction, rol: discord.Role):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    if not guild:
        await interaction.followup.send("Esto es solo para servidores.", ephemeral=True)
        return

    # Forzamos la carga de miembros
    await guild.chunk()
    
    total_miembros = len(guild.members)
    gente_con_rol = []
    
    for member in guild.members:
        if rol in member.roles and not member.bot:
            gente_con_rol.append(member.name)

    texto = f"**Total de miembros que ve el bot:** `{total_miembros}`\n\n"
    texto += f"**Gente con el rol {rol.name}:**\n"
    
    if len(gente_con_rol) == 0:
        texto += "❌ Ninguno. El bot no está viendo a nadie con este rol."
    else:
        texto += "\n".join([f"- {nombre}" for nombre in gente_con_rol])

    embed = discord.Embed(title="🕵️ Debug de Rol", description=texto, color=discord.Color.purple())
    await interaction.followup.send(embed=embed, ephemeral=True)

if __name__ == "__main__":
    bot.run(TOKEN)
