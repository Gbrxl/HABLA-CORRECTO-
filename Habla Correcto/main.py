import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
import random
import time

recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.pause_threshold = 0.6
recognizer.dynamic_energy_threshold = True

PALABRAS = {
    "facil":   [("gato","cat"),("perro","dog"),("casa","house"),("agua","water"),("pan","bread"),("sol","sun"),("luna","moon"),("libro","book"),("mesa","table"),("silla","chair")],
    "medio":   [("mariposa","butterfly"),("computadora","computer"),("ventana","window"),("biblioteca","library"),("zapato","shoe"),("paraguas","umbrella"),("elefante","elephant"),("estudiante","student"),("naranja","orange"),("hospital","hospital")],
    "dificil": [("murciélago","bat"),("ferrocarril","railway"),("supermercado","supermarket"),("conocimiento","knowledge"),("pronunciación","pronunciation"),("cumpleaños","birthday"),("medioambiente","environment"),("extraordinario","extraordinary"),("responsabilidad","responsibility"),("arquitectura","architecture")],
}

DURACION       = {"facil": 4, "medio": 5, "dificil": 6}
PUNTOS_ACIERTO = {"facil": 10, "medio": 20, "dificil": 35}
MAX_VIDAS      = 3
SAMPLE_RATE    = 44100


def grabar_y_reconocer(duracion):
    print(f"\n🎤 Habla ahora ({duracion} seg)...")
    for i in range(3, 0, -1):
        print(f"  {i}...", end=" ", flush=True)
        time.sleep(0.6)
    print("¡ya!\n")
    grabacion = sd.rec(int(duracion * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype="int16")
    sd.wait()
    wav.write("temp_audio.wav", SAMPLE_RATE, grabacion)

    with sr.AudioFile("temp_audio.wav") as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio, language="en-US").lower().strip()
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"Error de conexión: {e}")
        return None


def comparar(dicho, esperado):
    if dicho is None:
        return False
    dicho    = dicho.lower().strip()
    esperado = esperado.lower().strip()

   
    if dicho == esperado or esperado in dicho or dicho in esperado:
        return True

    
    minimo = int(len(esperado) * 0.6)
    if dicho[:minimo] == esperado[:minimo]:
        return True

    
    if len(dicho) > 1 and len(esperado) > 1 and dicho[:-1] == esperado[:-1]:
        return True

    return False


def jugar():
    nivel = input("Elige nivel (facil, medio, dificil): ").strip().lower()
    if nivel not in PALABRAS:
        print("Nivel no válido, se usará fácil.")
        nivel = "facil"

    palabras = PALABRAS[nivel].copy()
    random.shuffle(palabras)

    vidas  = MAX_VIDAS
    puntos = 0
    racha  = 0

    for palabra_es, palabra_en in palabras:
        print(f"\n{'❤️ ' * vidas}{'🖤 ' * (MAX_VIDAS - vidas)}  🏆 {puntos} pts  🔥 racha: {racha}")
        print(f"\n📖  {palabra_es.upper()}  — ¿cómo se dice en inglés?")

        dicho = grabar_y_reconocer(DURACION[nivel])

        if dicho:
            print(f"🗣️  Escuché: \"{dicho}\"")
        else:
            print("🤔 No entendí nada.")

        if comparar(dicho, palabra_en):
            racha  += 1
            bonus   = 5 if racha >= 3 else 0
            ganados = PUNTOS_ACIERTO[nivel] + bonus
            puntos += ganados
            print(f"✅ ¡Correcto! Era \"{palabra_en}\"  +{ganados} pts")
            if racha == 5 and vidas < MAX_VIDAS:
                vidas += 1
                print("💖 ¡Racha de 5! Vida restaurada.")
        else:
            racha  = 0
            vidas -= 1
            print(f"❌ Era \"{palabra_en}\"")
            if vidas == 0:
                print("\n💀 Sin vidas. Fin del juego.")
                break

        time.sleep(1.5)

    print(f"\n🏁 Juego terminado — Puntos: {puntos}")


def main():
    print("🎙️  Habla Correcto — practica tu pronunciación en inglés\n")
    while True:
        jugar()
        otra = input("\n¿Jugar de nuevo? (s / cualquier tecla para salir): ").strip().lower()
        if otra != "s":
            print("👋 ¡Hasta luego!")
            break


if __name__ == "__main__":
    main()