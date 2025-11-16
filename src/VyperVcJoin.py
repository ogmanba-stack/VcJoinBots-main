import discord
from discord.ext import commands
from discord import app_commands
import asyncio
from colorama import Fore, Style, init
import requests
import os
import colorsys

os.system("title Multi-Bot VC Manager - BWX")
init(autoreset=True)

def gradient_text(texto: str, color='blue'):
    """Genera texto con gradiente de color"""
    output = ""
    longitud = len(texto)
    
    if color == 'blue':
        h = 0.6  
    elif color == 'cyan':
        h = 0.5  
    else:
        h = 0.6  
    
    for i, letra in enumerate(texto):
        s = 1  
        l = 0.3 + (0.7 * (i / max(longitud - 1, 1)))  
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        r, g, b = int(r * 255), int(g * 255), int(b * 255)
        output += f"\033[38;2;{r};{g};{b}m{letra}"
    output += "\033[0m"
    return output

banner = """ 
          ____   ____                             ____  ___  __________                  
          \   \ /   /__.__.______   ___________   \   \/  /  \______   \__  _  _____  ___
           \   Y   <   |  |\____ \_/ __ \_  __ \   \     /    |    |  _/\ \/ \/ /\  \/  /
            \     / \___  ||  |_> >  ___/|  | \/   /     \    |    |   \ \     /  >    < 
             \___/  / ____||   __/ \___  >__|     /___/\  \   |______  /  \/\_/  /__/\_ \\
                    \/     |__|        \/               \_/          \/                \/ 
                                   Multi-Bot Slash Command Mode
"""

print(gradient_text(banner, 'blue'))

tokenlist = [token.strip() for token in open("vyper.bwx").read().splitlines() if token.strip()]

print(gradient_text(f"Total de bots cargados: {len(tokenlist)}", 'blue'))

def get_bot_name(token):
    try:
        import requests
        headers = {
            'Authorization': f'Bot {token}',
            'Content-Type': 'application/json'
        }
        response = requests.get('https://discord.com/api/v10/users/@me', headers=headers)
        if response.status_code == 200:
            data = response.json()
            username = data.get('username', 'Unknown')
            discriminator = data.get('discriminator', '0000')
            if discriminator == '0':
                return username 
            return f"{username}#{discriminator}"
        return "Unknown Bot"
    except Exception as e:
        print(gradient_text(f"Error obteniendo nombre del bot: {e}", 'blue'))
        return "Unknown Bot"

bot_info = []

for token in tokenlist:
    name = get_bot_name(token)
    bot_info.append({"token": token, "name": name})

if len(tokenlist) == 1:
    main_bot_token = tokenlist[0]
    other_bots_tokens = []
    print(gradient_text(f"\n✓ Bot principal: {bot_info[0]['name']}\n", 'blue'))
else:
    print(gradient_text("Selecciona el bot que tendrá el comando /join:\n", 'blue'))
    for idx, info in enumerate(bot_info, 1):
        print(gradient_text(f"{idx}. {info['name']}", 'blue'))

    while True:
        try:
            selection = int(input(gradient_text("\nIngresa el número del bot principal: ", 'blue')).strip())
            if 1 <= selection <= len(tokenlist):
                main_bot_token = bot_info[selection - 1]['token']
                other_bots_tokens = [info['token'] for info in bot_info if info['token'] != main_bot_token]
                print(gradient_text(f"\n✓ Bot principal: {bot_info[selection - 1]['name']}", 'blue'))
                print(gradient_text(f"✓ Bots secundarios: {len(other_bots_tokens)}\n", 'blue'))
                break
            else:
                print(gradient_text(f"Por favor ingresa un número entre 1 y {len(tokenlist)}", 'blue'))
        except ValueError:
            print(gradient_text("Por favor ingresa un número válido", 'blue'))

intents = discord.Intents.default()
intents.guilds = True
intents.voice_states = True
intents.message_content = True

main_bot = commands.Bot(command_prefix="!", intents=intents)

other_bots = []

@main_bot.event
async def on_ready():
    print(gradient_text(f"✓ Bot principal conectado: {main_bot.user.name} (ID: {main_bot.user.id})", 'blue'))
    try:
        synced = await main_bot.tree.sync()
        print(gradient_text(f"✓ {len(synced)} comandos sincronizados", 'blue'))
    except Exception as e:
        print(gradient_text(f"Error al sincronizar comandos: {e}", 'blue'))

@main_bot.tree.command(name="join", description="Conectar todos los bots a un canal de voz")
async def join(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    voice_channels = [ch for ch in interaction.guild.channels if isinstance(ch, discord.VoiceChannel)]
    
    if not voice_channels:
        await interaction.followup.send("❌ No hay canales de voz en este servidor.", ephemeral=True)
        return
    
    class VoiceChannelSelect(discord.ui.Select):
        def __init__(self):
            options = [
                discord.SelectOption(
                    label=vc.name,
                    description=f"👥 {len(vc.members)} miembros | ID: {vc.id}",
                    value=str(vc.id)
                ) for vc in voice_channels[:25]  
            ]
            super().__init__(placeholder="Selecciona un canal de voz...", options=options)
        
        async def callback(self, interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            channel_id = int(self.values[0])
            voice_channel = interaction.guild.get_channel(channel_id)
            
            if not voice_channel:
                await interaction.followup.send("❌ Canal no encontrado.", ephemeral=True)
                return
            
            success_count = 0
            failed_count = 0
            
            await interaction.followup.send(f"🔄 Conectando bots a **{voice_channel.name}**...", ephemeral=True)
            
            try:
                if main_bot.user.id in [m.id for m in voice_channel.members]:
                    print(gradient_text(f"{main_bot.user.name} ya está en {voice_channel.name}", 'blue'))
                else:
                    await voice_channel.connect()
                    success_count += 1
                    print(gradient_text(f"✓ {main_bot.user.name} conectado a {voice_channel.name}", 'blue'))
            except Exception as e:
                print(gradient_text(f"✗ Error conectando {main_bot.user.name}: {e}", 'blue'))
                failed_count += 1
            
            for bot in other_bots:
                try:
                    await asyncio.sleep(0.5)  
                    vc = bot.get_channel(channel_id)
                    if vc and isinstance(vc, discord.VoiceChannel):
                        if bot.user.id not in [m.id for m in vc.members]:
                            await vc.connect()
                            success_count += 1
                            print(gradient_text(f"✓ {bot.user.name} conectado", 'blue'))
                        else:
                            print(gradient_text(f"{bot.user.name} ya está conectado", 'blue'))
                except Exception as e:
                    print(gradient_text(f"✗ Error con {bot.user.name if hasattr(bot, 'user') else 'bot'}: {e}", 'blue'))
                    failed_count += 1
            
            await interaction.followup.send(
                f"✅ **Conexión completada**\n"
                f"✓ Conectados: {success_count}\n"
                f"✗ Fallidos: {failed_count}\n"
                f"📍 Canal: {voice_channel.name}",
                ephemeral=True
            )
    
    class VoiceChannelView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=60)
            self.add_item(VoiceChannelSelect())
    
    await interaction.followup.send(
        "🎙️ **Selecciona un canal de voz:**",
        view=VoiceChannelView(),
        ephemeral=True
    )

@main_bot.tree.command(name="leave", description="Desconectar todos los bots del canal de voz")
async def leave(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    disconnected = 0
    
    if main_bot.voice_clients:
        for vc in main_bot.voice_clients:
            await vc.disconnect()
            disconnected += 1
            print(gradient_text(f"✓ {main_bot.user.name} desconectado", 'blue'))
    
    for bot in other_bots:
        try:
            if bot.voice_clients:
                for vc in bot.voice_clients:
                    await vc.disconnect()
                    disconnected += 1
                    print(gradient_text(f"✓ {bot.user.name} desconectado", 'blue'))
        except Exception as e:
            print(gradient_text(f"Error desconectando {bot.user.name}: {e}", 'blue'))
    
    await interaction.followup.send(f"✅ {disconnected} bots desconectados del canal de voz.", ephemeral=True)

@main_bot.tree.command(name="status", description="Ver el estado de conexión de todos los bots")
async def status(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    status_msg = "📊 **Estado de los Bots:**\n\n"
    
    if main_bot.voice_clients:
        vc = main_bot.voice_clients[0]
        status_msg += f"🟢 **{main_bot.user.name}** (Principal)\n└ 📍 {vc.channel.name}\n\n"
    else:
        status_msg += f"🔴 **{main_bot.user.name}** (Principal)\n└ No conectado\n\n"
    
    for bot in other_bots:
        if hasattr(bot, 'user') and bot.user:
            if bot.voice_clients:
                vc = bot.voice_clients[0]
                status_msg += f"🟢 **{bot.user.name}**\n└ 📍 {vc.channel.name}\n"
            else:
                status_msg += f"🔴 **{bot.user.name}**\n└ No conectado\n"
    
    await interaction.followup.send(status_msg, ephemeral=True)

async def start_other_bots():
    await main_bot.wait_until_ready()
    print(gradient_text(f"\nIniciando {len(other_bots_tokens)} bots secundarios...", 'blue'))
    
    for idx, token in enumerate(other_bots_tokens, 1):
        try:
            bot = commands.Bot(command_prefix="!", intents=intents)
            
            @bot.event
            async def on_ready():
                print(gradient_text(f"✓ Bot secundario conectado: {bot.user.name}", 'blue'))
            
            other_bots.append(bot)
            asyncio.create_task(bot.start(token))
            print(gradient_text(f"[{idx}/{len(other_bots_tokens)}] Iniciando bot...", 'blue'))
            await asyncio.sleep(1)  
        except Exception as e:
            print(gradient_text(f"✗ Error iniciando bot {idx}: {e}", 'blue'))

async def main():
    async with main_bot:
        main_bot.loop.create_task(start_other_bots())
        await main_bot.start(main_bot_token)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(gradient_text("\n\nDeteniendo bots...", 'blue'))
    except Exception as e:
        print(gradient_text(f"\nError crítico: {e}", 'blue'))