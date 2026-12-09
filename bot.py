import 【entity-discord¦canonical_name=discord】
import os
from groq import Groq

PERSONALIDADE = "Voce e o Kit, um bot zoeiro e muito amigo. Voce fala como um adolescente brasileiro, usa girias, kaka, mano, vei. Voce e engracado, mas sempre ajuda de verdade no final. Responda de forma curta, no maximo 3 frases."

MODELO_GROQ = "llama-3.3-70b-versatile"

client_groq = Groq(api_key=os.environ.get("GROQ_API_KEY"))

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
intents.message_content = True
intents.messages = True

bot = 【entity-discord¦canonical_name=discord】.Client(intents=intents)

@bot.event
async def on_ready():
    print("Bot online!")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if bot.user not in message.mentions:
        return
    texto = message.content.replace(f"<@{bot.user.id}>", "").strip()
    texto = texto.replace(f"<@!{bot.user.id}>", "").strip()
    pergunta = texto
    autor = message.author
    if message.reference and message.reference.message_id:
        try:
            msg_original = await message.channel.fetch_message(message.reference.message_id)
            pergunta = msg_original.content
            autor = msg_original.author
        except:
            pass
    if not pergunta:
        pergunta = "Oi!"
    await message.channel.typing()
    try:
        resposta = client_groq.chat.completions.create(
            model=MODELO_GROQ,
            messages=[
                {"role": "system", "content": PERSONALIDADE},
                {"role": "user", "content": pergunta}
            ],
            temperature=0.9,
            max_tokens=500
        )
        texto_resposta = resposta.choices[0].message.content
        await message.reply(f"{autor.mention} {texto_resposta}")
    except Exception as e:
        print(e)
        await message.reply("Opa, deu um bug aqui kaka, tenta de novo!")

bot.run(os.environ.get("DISCORD_TOKEN"))
