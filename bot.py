import discord
from discord import app_commands
import asyncio
import os

# --- CONFIGURACIÓN ---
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

@bot.tree.command(name="enviar", description="Envía un DM a los usuarios de un rol específico.")
@app_commands.describe(
    rol="Seleccioná el rol al que querés enviarle el mensaje", 
    mensaje="El mensaje que vas a enviar"
)
async def enviar(interaction: discord.Interaction, rol: discord.Role, mensaje: str):
    
    has_bot_role = any(r.name.lower() == BOT_ROLE_NAME.lower() for r in interaction.user.roles)
    
    if interaction.user.id not in OWNER_IDS and not has_bot_role:
        embed_error = discord.Embed(
            title="❌ Acceso Denegado",
            description="No tenés el rol necesario para usar este comando.",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed_error, ephemeral=True)
        return

    embed_inicio = discord.Embed(
        title="🚀 Iniciando Envío Masivo",
        description=f"Buscando usuarios con el rol {rol.mention} y enviando los mensajes...",
        color=discord.Color.blue()
    )
    embed_inicio.set_footer(text="Por favor, esperá a que termine.")
    await interaction.response.send_message(embed=embed_inicio, ephemeral=True)
    
    guild = interaction.guild
    if not guild:
        await interaction.followup.send("Este comando solo se puede usar dentro de un servidor.", ephemeral=True)
        return

    # Forzamos la carga de miembros y mostramos en consola
    await guild.chunk()
    print(f"DEBUG: Se cargaron {len(guild.members)} miembros en total en el servidor.")
    
    enviados = 0
    fallidos = 0
    encontrados_con_rol = 0

    for member in guild.members:
        if member.bot or member.id == bot.user.id:
            continue
            
        if rol in member.roles:
            encontrados_con_rol += 1
            try:
                embed_md = discord.Embed(
                    title="📩 Mensaje del Servidor",
                    description=mensaje,
                    color=discord.Color.green()
                )
                embed_md.set_footer(text=f"Enviado por el sistema de {guild.name}")
                
                await member.send(embed=embed_md)
                enviados += 1
                print(f"✅ Mensaje enviado a: {member.name}")
                await asyncio.sleep(1.0) 
            except discord.Forbidden:
                fallidos += 1
                print(f"❌ Falló {member.name}: Tiene los MDs cerrados.")
            except Exception as e:
                fallidos += 1
                print(f"❌ Error con {member.name}: {e}")

    print(f"DEBUG: Se encontraron {encontrados_con_rol} usuarios con el rol {rol.name}.")

    if enviados == 0 and fallidos == 0:
        embed_fin = discord.Embed(
            title="⚠️ Nadie encontrado",
            description=f"El bot no encontró a nadie con el rol {rol.mention} o no tiene permiso para ver la lista de miembros.",
            color=discord.Color.orange()
        )
        await interaction.followup.send(embed=embed_fin, ephemeral=True)
        return

    embed_fin = discord.Embed(
        title="✅ Envío Finalizado",
        description="El bot terminó de mandar todos los mensajes.",
        color=discord.Color.green()
    )
    embed_fin.add_field(name="Rol objetivo", value=rol.mention, inline=True)
    embed_fin.add_field(name="Enviados exitosamente", value=f"`{enviados}`", inline=True)
    embed_fin.add_field(name="Fallidos (MD cerrados)", value=f"`{fallidos}`", inline=True)
    
    await interaction.followup.send(embed=embed_fin, ephemeral=True)

if __name__ == "__main__":
    bot.run(TOKEN)
