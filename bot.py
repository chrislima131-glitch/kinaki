import 【entity-discord¦canonical_name=discord】
import os
from groq import Groq

# ============ CONFIGURAÇÃO - É AQUI QUE VOCÊ PERSONALIZA ============

# 1. SUA PERSONALIDADE - Mude esse texto pra ele ser quem você quiser!
PERSONALIDADE = """
Você é o Kit, um bot zoeiro e muito amigo.
Você fala como um adolescente brasileiro, usa gírias, "kaka", "mano", "véi".
Você é engraçado, mas sempre ajuda de verdade no final.
Você nunca fala que é uma IA, você é só o Kit.
Responda sempre de forma curta e direta, no máximo 3 frases, a não ser que peçam explicação longa.
"""

# 2. Modelo da Groq - Deixa esse mesmo, é o melhor grátis
MODELO_GROQ = "llama-3.3-70b-versatile"

# ====================================================================

client_groq = Groq(api_key=os.environ.get("GROQ_API_KEY"))

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
intents.message_content = True
intents.messages = True

bot = 【entity-discord¦canonical_name=discord】.Client(intents=intents)

# Memória curta pra ele lembrar da conversa
historico = {}

@bot.event
async def on_ready():
    print(f"Logado como {bot.user} - Bot pronto!")

@bot.event
async def on_message(message):
    # Ignora mensagem dele mesmo
    if message.author == bot.user:
        return

    # Só responde se ele foi marcado
    if bot.user not in message.mentions:
        return

    # Tira o @bot do texto pra ficar limpo
    texto_atual = message.content.replace(f"<@{bot.user.id}>", "").strip()
    texto_atual = texto_atual.replace(f"<@!{bot.user.id}>", "").strip()

    pergunta_final = texto_atual
    autor_para_marcar = message.author
    contexto_extra = ""

    # CASO 2: Se a mensagem é uma RESPOSTA a outra mensagem
    if message.reference and message.reference.message_id:
        try:
            msg_original = await message.channel.fetch_message(message.reference.message_id)
            # Se a pessoa marcou o bot pra responder POR ELA
            # Ex: Pessoa A: "quanto é 2+2?" / Você responde: "@bot responde por mim?"
            # Ele vai responder a pergunta da Pessoa A e marcar a Pessoa A
            
            pergunta_final = msg_original.content
            autor_para_marcar = msg_original.author
            contexto_extra = f"O usuário {message.author.display_name} pediu pra você responder no lugar dele. "
        except:
            pass

    if not pergunta_final:
        pergunta_final = "Oi!"

    await message.channel.typing()

    # Pega o histórico do canal
    canal_id = message.channel.id
    if canal_id not in historico:
        historico[canal_id] = []
    
    historico[canal_id].append({"role": "user", "content": f"{message.author.display_name} disse: {pergunta_final}"})
    # Mantém só as últimas 6 mensagens pra não ficar pesado
    historico[canal_id] = historico[canal_id][-6:]

    try:
        resposta_ia = client_groq.chat.completions.create(
            model=MODELO_GROQ,
            messages=[
                {"role": "system", "content": PERSONALIDADE + contexto_extra},
                *historico[canal_id]
            ],
            temperature=0.9,
            max_tokens=500
        )
        texto_resposta = resposta_ia.choices[0].message.content

        historico[canal_id].append({"role": "assistant", "content": texto_resposta})

        # Se foi "responde por mim", ele marca a pessoa original
        if message.reference and message.reference.message_id:
            await message.reply(f"{autor_para_marcar.mention} {texto_resposta}")
        else:
            await message.reply(texto_resposta)

    except Exception as e:
        print(f"Erro: {e}")
        await message.reply("Opa, deu um bug aqui kaka, tenta de novo!")

bot.run(os.environ.get("DISCORD_TOKEN"))