import discord
from discord.ext import commands
from discord import app_commands
import os
import asyncio
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)

# Cargar variables de entorno
TOKEN = os.environ.get("DISCORD_TOKEN")

if not TOKEN:
    raise ValueError("❌ DISCORD_TOKEN no está configurado en las variables de entorno")

CANAL_PRESENTACIONES_ID = 1390039236396322948  # #presentaciones
CANAL_GALERIA_ID = 1363992765532209203         # 🐉𝙶alería

# Configurar intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True
intents.members = True

# Crear bot
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    print(f"🔗 Bot ID: {bot.user.id}")
    print(f"🌐 Conectado a {len(bot.guilds)} servidores")
    
    try:
        synced = await bot.tree.sync()
        print(f"🌐 Slash commands sincronizados: {len(synced)} comandos")
    except Exception as e:
        print(f"❌ Error al sincronizar comandos: {e}")

@bot.event
async def on_error(event, *args, **kwargs):
    print(f"❌ Error en evento {event}: {args}")

@bot.tree.command(name="presentacion", description="Envía tu presentación personal al canal de presentaciones")
@app_commands.describe(
    nombre="Tu nombre (máx 30 letras)",
    edad="Tu edad (ej: 21)",
    gustos="Tus gustos (máx 120 letras)",
    hobbies="Tus hobbies (máx 120 letras)",
    dato_curioso="Un dato curioso sobre ti (máx 150 letras)"
)
async def presentacion(
    interaction: discord.Interaction,
    nombre: str,
    edad: str,
    gustos: str,
    hobbies: str,
    dato_curioso: str
):
    try:
        await interaction.response.defer(ephemeral=True)

        # Validaciones de longitud
        if len(nombre) > 30:
            await interaction.followup.send("❌ El nombre no puede superar 30 caracteres.", ephemeral=True)
            return
        
        if len(gustos) > 120:
            await interaction.followup.send("❌ Los gustos no pueden superar 120 caracteres.", ephemeral=True)
            return
            
        if len(hobbies) > 120:
            await interaction.followup.send("❌ Los hobbies no pueden superar 120 caracteres.", ephemeral=True)
            return
            
        if len(dato_curioso) > 150:
            await interaction.followup.send("❌ El dato curioso no puede superar 150 caracteres.", ephemeral=True)
            return

        # Validación de edad
        try:
            edad_num = int(edad)
            if not (10 <= edad_num <= 100):
                await interaction.followup.send("❌ La edad debe ser un número entre 10 y 100.", ephemeral=True)
                return
        except ValueError:
            await interaction.followup.send("❌ La edad debe ser un número válido.", ephemeral=True)
            return

        user = interaction.user
        canal_presentaciones = bot.get_channel(CANAL_PRESENTACIONES_ID)
        canal_galeria = bot.get_channel(CANAL_GALERIA_ID)

        if not canal_presentaciones:
            await interaction.followup.send("❌ No se pudo encontrar el canal de presentaciones.", ephemeral=True)
            return
            
        if not canal_galeria:
            await interaction.followup.send("❌ No se pudo encontrar el canal de galería.", ephemeral=True)
            return

        await interaction.followup.send(
            "📸 Presentación registrada.\n😊 Ahora tienes **3 minutos con 20 segundos** para enviar tu imagen en el canal 🐉𝙶alería. Esta se mostrará en tu presentación. De no enviar, tu presentación no tendrá imagen.",
            ephemeral=True
        )

        # Esperar por la imagen
        await asyncio.sleep(200)  # 3 minutos 20 segundos

        imagen = None
        mensaje_imagen = None

        try:
            async for mensaje in canal_galeria.history(limit=50, after=interaction.created_at):
                if mensaje.author.id == user.id and mensaje.attachments:
                    imagen = mensaje.attachments[0]
                    mensaje_imagen = mensaje
                    break
        except Exception as e:
            print(f"❌ Error al buscar imagen: {e}")

        # Construir embed
        embed = discord.Embed(
            title=f"🐈 Presentación de {user.display_name}",
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(name="︿︿⟡ ⭐ Nombre", value=nombre, inline=False)
        embed.add_field(name="︿︿⟡ 🎂 Edad", value=f"{edad} años", inline=False)
        embed.add_field(name="︿︿⟡ 🎯 Gustos", value=gustos, inline=False)
        embed.add_field(name="︿︿⟡ 🎨 Hobbies", value=hobbies, inline=False)
        embed.add_field(name="︿︿⟡ 🤔 Dato curioso", value=dato_curioso, inline=False)

        files = []
        if imagen:
            try:
                file = await imagen.to_file()
                embed.set_image(url=f"attachment://{file.filename}")
                files.append(file)
            except Exception as e:
                print(f"❌ Error al procesar imagen: {e}")

        # Enviar presentación
        await canal_presentaciones.send(embed=embed, files=files)

        # Intentar borrar imagen original
        if mensaje_imagen:
            try:
                await mensaje_imagen.delete()
            except discord.Forbidden:
                print("❌ Sin permisos para eliminar mensajes en Galería.")
            except Exception as e:
                print(f"❌ Error al eliminar mensaje: {e}")

        await interaction.followup.send("✅ Tu presentación ha sido publicada en #presentaciones.", ephemeral=True)

    except Exception as e:
        print(f"❌ Error en comando presentacion: {e}")
        try:
            await interaction.followup.send("❌ Ocurrió un error al procesar tu presentación.", ephemeral=True)
        except:
            pass

def main():
    try:
        bot.run(TOKEN)
    except Exception as e:
        print(f"❌ Error fatal al iniciar el bot: {e}")

if __name__ == "__main__":
    main()
