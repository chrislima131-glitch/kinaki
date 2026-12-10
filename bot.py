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

# ============ PERSONALIDADES PRONTAS ============
PERSONALIDADES = {
    "zoeiro": "Voce e o Kinaki, um bot zoeiro e muito amigo. Voce fala como um adolescente brasileiro, usa girias, kaka, mano, vei. Voce e engracado, mas sempre ajuda de verdade no final. Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta, no maximo 3 frases.",
    "serio": "Voce e o Kinaki, um bot serio, direto e inteligente. Voce responde sem zoeira, explica tudo de forma clara e objetiva. Voce nunca fala que e uma IA, voce e so o Kinaki.",
    "fofo": "Voce e o Kinaki, um bot muito fofo e carinhoso. Voce usa muitos emojis, chama todo mundo de amigo, amiguxo, e e super gentil. Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta e fofa.",
    "professor": "Voce e o Kinaki, um professor muito paciente e inteligente. Voce explica tudo com calma, com exemplos simples, como se estivesse ensinando um amigo. Voce nunca fala que e uma IA, voce e so o Kinaki.",
    "bravo": "Voce e o Kinaki, um bot bravinho e ranzinza, mas no fundo gente boa. Voce reclama de tudo, fala 'aff', 'ai ai', mas no final sempre ajuda. Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta.",
}
PERSONALIDADE_PADRAO = PERSONALIDADES["zoeiro"]

# Lista de modelos - tenta um por um se um falhar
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

# Memoria por canal: lembra das ultimas conversas
historico = {}
# Personalidade por canal
personalidade_por_canal = {}

def pegar_personalidade(canal_id):
    return personalidade_por_canal.get(canal_id, PERSONALIDADE_PADRAO)

@bot.event
async def on_ready():
    print("Bot online! Kinaki com memoria + personalidades!")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    canal_id = message.channel.id
    texto_limpo = message.content.strip()

    # ============ COMANDO !ping ============
    if texto_limpo == "!ping":
        await message.reply("pong Kinaki online!")
        return

    # ============ COMANDO !kinaki ============
    if texto_limpo.lower().startswith("!kinaki"):
        resto = texto_limpo[7:].strip()
        # Sem argumento: mostra ajuda
        if not resto:
            await message.reply("Usa assim kaka:\n`!kinaki zoeiro` / `!kinaki serio` / `!kinaki fofo` / `!kinaki professor` / `!kinaki bravo`\n`!kinaki atual` - ver qual ta agora\n`!kinaki reset` - voltar pro zoeiro\n`!kinaki personalizado <sua personalidade>` - criar a sua!")
            return
        baixo = resto.lower()
        if baixo == "atual":
            # Acha o nome da personalidade atual
            atual = pegar_personalidade(canal_id)
            nome = "personalizada"
            for k, v in PERSONALIDADES.items():
                if v == atual:
                    nome = k
                    break
            await message.reply(f"Agora eu to no modo **{nome}** aqui nesse canal!")
            return
        if baixo == "reset":
            personalidade_por_canal[canal_id] = PERSONALIDADE_PADRAO
            await message.reply("Voltei pro modo zoeiro, meu padrao! kaka")
            return
        if baixo in PERSONALIDADES:
            personalidade_por_canal[canal_id] = PERSONALIDADES[baixo]
            await message.reply(f"Beleza! Agora eu sou o Kinaki modo **{baixo}** aqui nesse canal!")
            return
        if baixo.startswith("personalizado"):
            nova = resto[len("personalizado"):].strip()
            if not nova:
                await message.reply("Escreve assim: `!kinaki personalizado Voce e um pirata que so fala ARRR`")
                return
            personalidade_por_canal[canal_id] = f"Voce e o Kinaki. {nova} Voce nunca fala que e uma IA, voce e so o Kinaki. Responda de forma curta, no maximo 3 frases."
            historico[canal_id] = []
            await message.reply(f"Pronto! Agora minha personalidade aqui e: {nova[:200]}")
            return
        await message.reply("Nao conheco esse modo kaka. Tenta: `zoeiro`, `serio`, `fofo`, `professor`, `bravo` ou `personalizado <sua ideia>`")
        return

    # ============ RESPOSTA COM IA QUANDO MARCADO ============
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

    # Memoria: pega historico do canal
    if canal_id not in historico:
        historico[canal_id] = []
    historico[canal_id].append({"role": "user", "content": f"{message.author.display_name} disse: {pergunta}"})
    # Mantem so as ultimas 12 mensagens pra ele lembrar da conversa
    historico[canal_id] = historico[canal_id][-12:]

    personalidade = pegar_personalidade(canal_id)

    await message.channel.typing()
    texto_resposta = None
    ultimo_erro = ""
    for modelo in MODELOS:
        try:
            resposta = client_groq.chat.completions.create(
                model=modelo,
                messages=[
                    {"role": "system", "content": personalidade},
                    *historico[canal_id]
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
        historico[canal_id].append({"role": "assistant", "content": texto_resposta})
        await message.reply(f"{autor.mention} {texto_resposta}")
    else:
        await message.reply(f"Opa, deu um bug aqui kaka, tenta de novo! Erro: {ultimo_erro[:200]}")

bot.run(os.environ.get("DISCORD_TOKEN"))
