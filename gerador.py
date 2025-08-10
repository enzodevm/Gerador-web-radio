import os
from flask import Flask, Response
from pyngrok import ngrok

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

# Função para gerar áudio em streaming
def stream_musicas():
    while True:  # Loop infinito
        for musica in musicas:
            print(f"Tocando: {os.path.basename(musica)}")
            with open(musica, "rb") as f:
                chunk = f.read(4096)  # lê 4 KB por vez
                while chunk:
                    yield chunk
                    chunk = f.read(4096)

@app.route('/')
def radio():
    return Response(stream_musicas(), mimetype="audio/mpeg")

if __name__ == "__main__":
    # Inicia túnel no ngrok
    print("🔗 Criando link público...")
    public_url = ngrok.connect(porta, "http")
    print(f"🌍 Link público do rádio: {public_url}")

    # Inicia servidor Flask
    app.run(host="0.0.0.0", port=porta, threaded=True)
