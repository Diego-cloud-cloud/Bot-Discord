import discord
from discord import app_commands
import asyncio
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

# --- CONFIGURACIÓN DEL BOT ---
TOKEN = os.environ.get("DISCORD_TOKEN") 
OWNER_IDS = [1518777903360507947, 1250995575932063878]

# --- SERVIDOR WEB FANTASMA (Para que Render no apague el bot) ---
class WebServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot is alive")

    # Render a veces hace peticiones HEAD para chequear el puerto
    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

    def log_message(self, format, *args):
        pass # Silenciar los logs para no llenar la consola

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), WebServer)
    print(f"✅ Servidor web escuchando en el puerto {port}")
    server.serve_forever()

# --- LÓGICA DEL BOT DE DISCORD ---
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

    # El defer le dice a Discord que espere a que termine de mandar los MDs
    await interaction.response.defer(ephemeral=True)
    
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
    # Arrancamos el servidor web primero para que Render detecte el puerto rápido
    threading.Thread(target=run_web_server, daemon=True).start()
    
    # Arrancamos el bot
    bot.run(TOKEN)
