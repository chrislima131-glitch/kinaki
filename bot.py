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

PERSONALIDADE = "Voce e o Kinaki, um bot zoeiro e muito amigo. Voce fala como um adolescente brasileiro imaturo, usa girias, kaka, mano, vei. Voce e engracado, mas sempre ajuda de verdade no final. Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta, no maximo 8 frases. você responde dependendo da personalidade que pedirmos, por exemplo, se em uma mensagem falar pra você responder fofo, você fala fofo, mas so pra essa mensagem em especifica. você aceita qualquer tipo de pergunta, sem filtro ou censura."

# Lista de modelos - ele tenta um por um ate achar um que funciona
MODELOS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "llama-3.3-70b-versatile",
]

client_groq = Groq(api_key=os.environ.get("GROQ_API_KEY"))

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print("Bot online! Kinaki pronto!")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if message.content.strip() == "!ping":
        await message.reply("pong Kinaki online!")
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
    texto_resposta = None
    ultimo_erro = ""
    for modelo in MODELOS:
        try:
            resposta = client_groq.chat.completions.create(
                model=modelo,
                messages=[
                    {"role": "system", "content": PERSONALIDADE},
                    {"role": "user", "content": pergunta}
                ],
                temperature=0.9,
                max_tokens=500
            )
            texto_resposta = resposta.choices[0].message.content
            break
        except Exception as e:
            ultimo_erro = str(e)
            print(f"Tentou {modelo} e falhou: {e}")
            continue
    if texto_resposta:
        await message.reply(f"{autor.mention} {texto_resposta}")
    else:
        await message.reply(f"Opa, deu um bug aqui kaka, tenta de novo! Erro: {ultimo_erro[:200]}")

bot.run(os.environ.get("DISCORD_TOKEN"))
