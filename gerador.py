import os
import random
from flask import Flask, Response, request
from pyngrok import ngrok
import time

# Perguntas ao usuário
porta = int(input("Digite a porta para o servidor de rádio: "))
pasta = input("Digite o caminho da pasta com as músicas: ")

# Lista de músicas
musicas = [os.path.join(pasta, m) for m in os.listdir(pasta) if m.lower().endswith(('.mp3', '.ogg'))]
if not musicas:
    print("❌ Nenhuma música encontrada na pasta!")
    exit()

# Configura o Flask
app = Flask(__name__)
ouvintes = 0  # Contador de ouvintes

# Função para gerar áudio em streaming
def stream_musicas():
    while True:
        random.shuffle(musicas)  # Embaralha a ordem das músicas
        for musica in musicas:
            print(f"🎵 Tocando: {os.path.basename(musica)}")
            with open(musica, "rb") as f:
                chunk = f.read(4096)
                while chunk:
                    yield chunk
                    chunk = f.read(4096)
            time.sleep(1)  # Pausa curta entre músicas

@app.before_request
def contar_ouvintes():
    global ouvintes
    if request.endpoint == "radio":
        ouvintes += 1

@app.after_request
def depois_resposta(response):
    global ouvintes
    if request.endpoint == "radio":
        ouvintes = max(0, ouvintes - 1)
    return response

@app.route('/')
def radio():
    return Response(stream_musicas(), mimetype="audio/mpeg")

@app.route('/status')
def status():
    return f"📻 Rádio online! Ouvintes atuais: {ouvintes}"

if __name__ == "__main__":
    try:
        # Tentando iniciar no ngrok
        print("🔗 Tentando criar link público via ngrok...")
        public_url = ngrok.connect(porta, "http")
        print(f"🌍 Link público do rádio: {public_url}")
    except Exception:
        print("⚠️ Não foi possível conectar ao ngrok. Iniciando localmente...")
        print(f"📡 Acesse: http://127.0.0.1:{porta}")

    app.run(host="0.0.0.0", port=porta, threaded=True)
