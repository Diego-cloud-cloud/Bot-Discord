import discord
from discord import app_commands
import asyncio
import os # <-- Importante

# --- CONFIGURACIÓN ---
# Ahora el token se lee desde el sistema, no del código
TOKEN = os.environ.get("DISCORD_TOKEN") 
OWNER_IDS = [1518777903360507947, 1250995575932063878]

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

@bot.tree.command(name="enviar", description="Envía un DM solo a los que tienen el rol 'Friends'.")
@app_commands.describe(mensaje="El mensaje que quieres enviar.")
async def enviar(interaction: discord.Interaction, mensaje: str):
    if interaction.user.id not in OWNER_IDS:
        await interaction.response.send_message("❌ No tienes permiso para usar este comando.", ephemeral=True)
        return

    await interaction.response.send_message("⏳ Buscando a los 'Friends' y enviando DMs...", ephemeral=True)
    
    guild = interaction.guild
    if not guild:
        await interaction.followup.send("Este comando solo se puede usar dentro de un servidor.", ephemeral=True)
        return

    enviados = 0
    fallidos = 0

    for member in guild.members:
        if member.bot or member.id == bot.user.id:
            continue
            
        has_friend_role = False
        for role in member.roles:
            if "friend" in role.name.lower():
                has_friend_role = True
                break
                
        if has_friend_role:
            try:
                await member.send(mensaje)
                enviados += 1
                print(f"✅ Mensaje enviado a: {member.name}")
                await asyncio.sleep(1.0)
            except discord.Forbidden:
                fallidos += 1
                print(f"❌ Falló {member.name}: Tiene los MDs cerrados.")
            except Exception as e:
                fallidos += 1
                print(f"❌ Error con {member.name}: {e}")

    await interaction.followup.send(
        f"✅ **Envío terminado.**\n> Enviados: `{enviados}`\n> Fallidos: `{fallidos}`", 
        ephemeral=True
    )

if __name__ == "__main__":
    bot.run(TOKEN)