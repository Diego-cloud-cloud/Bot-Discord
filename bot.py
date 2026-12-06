import discord
from discord import app_commands
import asyncio
import os

# --- CONFIGURACIÓN ---
TOKEN = os.environ.get("DISCORD_TOKEN") 
# IDs de los dueños por las dudas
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

@bot.tree.command(name="enviar", description="Envía un DM a todos los usuarios con un rol específico.")
@app_commands.describe(
    rol="Seleccioná el rol al que querés enviarle el mensaje", 
    mensaje="El mensaje que vas a enviar"
)
async def enviar(interaction: discord.Interaction, rol: discord.Role, mensaje: str):
    # 1. Control de permisos: Si no es owner y tampoco tiene el rol del bot, lo echamos.
    has_bot_role = any(r.name.lower() == bot.user.name.lower() for r in interaction.user.roles)
    
    if interaction.user.id not in OWNER_IDS and not has_bot_role:
        await interaction.response.send_message("❌ No tienes permiso para usar este comando.", ephemeral=True)
        return

    # 2. Avisamos que arrancó
    await interaction.response.defer(ephemeral=True)
    
    guild = interaction.guild
    if not guild:
        await interaction.followup.send("Este comando solo se puede usar dentro de un servidor.", ephemeral=True)
        return

    enviados = 0
    fallidos = 0

    # 3. Recorremos los miembros y chequeamos si tienen el rol elegido
    for member in guild.members:
        if member.bot or member.id == bot.user.id:
            continue
            
        # Si el miembro tiene el rol seleccionado
        if rol in member.roles:
            try:
                await member.send(mensaje)
                enviados += 1
                print(f"✅ Mensaje enviado a: {member.name} (Rol: {rol.name})")
                await asyncio.sleep(1.0) # Pausa de 1 seg para evitar spam
            except discord.Forbidden:
                fallidos += 1
                print(f"❌ Falló {member.name}: Tiene los MDs cerrados.")
            except Exception as e:
                fallidos += 1
                print(f"❌ Error con {member.name}: {e}")

    # 4. Reporte final
    await interaction.followup.send(
        f"✅ **Envío terminado.**\n> **Rol:** `{rol.name}`\n> Enviados: `{enviados}`\n> Fallidos: `{fallidos}`", 
        ephemeral=True
    )

if __name__ == "__main__":
    bot.run(TOKEN)
