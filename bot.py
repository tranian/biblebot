import discord
import asyncio
from dotenv import load_dotenv
from discord.ext import commands
from samtts import SamTTS
import requests
from urllib.request import Request, urlopen
import json
import subprocess
import os
from llama_cpp import Llama

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
load_dotenv()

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
    output = llm((os.getenv("TESTTALK_PROMPT") + arg + "A: "), max_tokens=200, stop=["Q:"])
    print(output)
    await ctx.reply(output["choices"][0]["text"])

@bot.command()
async def testconverse(ctx, *, arg):
    output = llm((os.getenv("TESTCONVERSE_PROMPT") + arg + "A: "), max_tokens=200, stop=["Q:"])
    response = output["choices"][0]["text"]
    SamTTS(speed=85, pitch=100, throat=128, mouth=100).save(response, "response.wav")
    source = discord.FFmpegPCMAudio("response.wav", options='-filter:a "volume=0.5"')
    channel = ctx.author.voice.channel
    voice_client = await channel.connect()
    await ctx.reply(response)
    voice_client.play(source, after=lambda e: printf("playback error: {e}" if e else "Finished playing"))
    while voice_client.is_playing():
        await asyncio.sleep(1)

    await voice_client.disconnect()
    os.remove("./response.wav")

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
    

@bot.command()
async def verse(ctx, *, arg=""):
    try:
        """
        headers = {
            "User-Agent": "Mozilla/5.0"
        }
        response = requests.get("https://labs.bible.org/api?passage=random&type=json", headers=headers).raise_for_status().json()
        """
        url_verse = "https://labs.bible.org/api?passage=random&type=json&formatting=plain"
        request = Request(
                url_verse,
                headers={'User-Agent': 'Mozilla/5.0'}
        )
        response = urlopen(request)
        json_response = json.loads(response.read())
        verse = json_response[0]

        book = verse["bookname"]
        chapter = verse["chapter"]
        verse_number = verse["verse"]
        text = verse["text"]
        output = book + " " + chapter + ":" + verse_number + "\n" + text
    except Exception as e:
        output = "Error: " + str(e)
    arg_list = arg.lower().split()
    verbose = False
    if "--verbose" in arg_list or "-v" in arg_list:
        verbose = True
    await ctx.send(output)
    if verbose:
        channel = ctx.author.voice.channel
        voice_client = await channel.connect()
        SamTTS(speed=85, pitch=100, throat=128, mouth=100).save(output, "verse.wav")
        source = discord.FFmpegPCMAudio("./verse.wav", options='-filter:a "volume=0.5"')
        voice_client.play(source, after=lambda e: print(f"playback error: {e}" if e else "Finished playing"))
        while voice_client.is_playing():
            await asyncio.sleep(1)
        await voice_client.disconnect()
        os.remove('./verse.wav')

    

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

bot.run(os.getenv("TOKEN"))
