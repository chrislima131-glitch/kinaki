import discord
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from groq import Groq

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Kinaki online!")
    def log_message(self, format, *args):
        pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()

PERSONALIDADE = "Voce e o Kinaki, um bot zoeiro e muito amigo. Voce fala como um adolescente brasileiro, usa girias, kaka, mano, vei. Voce e engracado, mas sempre ajuda de verdade no final. Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta, no maximo 3 frases."

MODELO_GROQ = "llama-3.1-8b-instant"

client_groq = Groq(api_key=os.environ.get("GROQ_API_KEY"))

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print("Bot online! VERSAO DEBUG 2")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    # TESTE: se mandar !ping ele tem que responder pong, sem usar Groq
    if message.content.strip() == "!ping":
        await message.reply("pong DEBUG 2 - codigo novo rodando!")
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
        print(f"ERRO GROQ: {e}")
        await message.reply(f"DEBUG ERRO: {str(e)[:1000]}")

bot.run(os.environ.get("DISCORD_TOKEN"))
