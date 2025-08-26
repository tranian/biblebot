import discord
import asyncio
from dotenv import load_dotenv
from discord.ext import commands
from samtts import SamTTS

import subprocess
import os
from llama_cpp import Llama

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents)
llm = Llama(model_path="./models/sha256-f5074b1221da0f5a2910d33b642efa5b9eb58cfdddca1c79e16d7ad28aa2b31f", n_gpu_layers=-1, n_ctx=2048)

@bot.command()
async def ping(ctx):
    print("pong")
    await ctx.send("pong")

@bot.command()
async def speak(ctx, *, arg):
    channel = ctx.author.voice.channel
    voice_client = await channel.connect()
    SamTTS(speed=85, pitch=100, throat=128, mouth=100).save(arg, "test.wav")
    source = discord.FFmpegPCMAudio(("test.wav"), options='-filter:a "volume=0.5"')
    voice_client.play(source, after=lambda e : print(f"playback error: {e}" if e else "Finished playing"))
    while voice_client.is_playing():
        await asyncio.sleep(1)

    await voice_client.disconnect()
    os.remove('./test.wav')

@bot.command()
async def testtalk(ctx, *, arg):
    output = llm(("Write a response pretending to be a digtial zealous priest. Q: " + arg + "A: "), max_tokens=100, stop=["Q:"])
    print(output)
    await ctx.send(output["choices"][0]["text"])



@bot.command()
async def vctest(ctx):
    channel = ctx.author.voice.channel
    voice_client = await channel.connect()
    source = discord.FFmpegPCMAudio("./daisybell.ogg")
    voice_client.play(source, after=lambda e : print(f"playback error: {e}" if e else "Finished playing"))

    while voice_client.is_playing():
        await asyncio.sleep(1)

    await voice_client.disconnect()
    pass
    
    

@bot.event
async def on_ready():
        print(f'Logged on as {bot.user}')

"""
@bot.event
async def on_message(message):
    print(f'Message from {message.author}: {message.content}')
"""

intents = discord.Intents.default()
intents.message_content = True

bot.run("")
