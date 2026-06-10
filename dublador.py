import whisper
from deep_translator import GoogleTranslator
import edge_tts
import asyncio
from pydub import AudioSegment
import os

async def processar_dublagem(video_path, idioma_destino='pt'):
    print("1. Ouvindo e transcrevendo o filme... (Isso vai demorar bastante para 2 horas de vídeo!)")
    modelo = whisper.load_model("base") # Usando o modelo 'base' para não travar seu PC
    resultado = modelo.transcribe(video_path)
    
    tradutor = GoogleTranslator(source='auto', target=idioma_destino)
    
    # Criar uma trilha de áudio vazia de 3 horas (para garantir que cabe tudo)
    duracao_filme_ms = 10800000 
    trilha_dublada = AudioSegment.silent(duration=duracao_filme_ms)
    
    print("2. Traduzindo e gerando as vozes em português...")
    for i, segmento in enumerate(resultado['segments']):
        inicio_ms = int(segmento['start'] * 1000)
        texto_original = segmento['text']
        
        try:
            texto_traduzido = tradutor.translate(texto_original)
            
            arquivo_temp = f"temp_{i}.mp3"
            voz = "pt-BR-AntonioNeural" # Voz masculina. Para feminina, use "pt-BR-FranciscaNeural"
            comunicador = edge_tts.Communicate(texto_traduzido, voz)
            await comunicador.save(arquivo_temp)
            
            audio_fala = AudioSegment.from_mp3(arquivo_temp)
            trilha_dublada = trilha_dublada.overlay(audio_fala, position=inicio_ms)
            
            os.remove(arquivo_temp)
            print(f"Feito: {texto_traduzido}")
        except Exception as e:
            print(f"Erro num trecho, pulando... {e}")

    print("3. Salvando o áudio dublado...")
    trilha_dublada.export("audio_dublado_final.mp3", format="mp3")
    print("Sucesso! O arquivo de áudio foi gerado.")

# Rodar o programa com o nosso filme
asyncio.run(processar_dublagem("filme.mp4"))