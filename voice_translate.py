import io
import time
import pyaudio
import simpleaudio as sa
from google.cloud import speech, translate_v2 as translate, texttospeech
from dotenv import load_dotenv
import wave

def record_audio(duration=5, rate=16000, chunk=1024):
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=rate, input=True, frames_per_buffer=chunk)
    print(f"Recording for {duration} seconds...")
    frames = [stream.read(chunk) for _ in range(0, int(rate / chunk * duration))]
    stream.stop_stream()
    stream.close()
    p.terminate()
    return b''.join(frames)

def speech_to_text(audio_content, language_code='en-IN'):
    client = speech.SpeechClient()
    audio = speech.RecognitionAudio(content=audio_content)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=16000,
        language_code=language_code
    )
    response = client.recognize(config=config, audio=audio)
    transcript = ''
    for result in response.results:
        transcript += result.alternatives[0].transcript
    return transcript

def translate_text(text, target_lang='hi'):
    client = translate.Client()
    result = client.translate(text, target_language=target_lang)
    return result['translatedText']

def text_to_speech_audio_bytes(text, language_code='hi-IN', gender=texttospeech.SsmlVoiceGender.NEUTRAL):
    client = texttospeech.TextToSpeechClient()
    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(
        language_code=language_code,
        ssml_gender=gender
    )
    audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.LINEAR16)
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config
    )
    return response.audio_content

def play_audio_bytes(audio_bytes):
    with io.BytesIO(audio_bytes) as audio_file:
        with wave.open(audio_file, 'rb') as wave_read:
            wave_obj = sa.WaveObject(wave_read.readframes(wave_read.getnframes()),
                                    wave_read.getnchannels(),
                                    wave_read.getsampwidth(),
                                    wave_read.getframerate())
            play_obj = wave_obj.play()
            play_obj.wait_done()

def main():
    load_dotenv()
    print("Starting voice-to-voice translator. Press Ctrl+C to exit.")
    try:
        while True:
            audio_data = record_audio(duration=5)
            source_text = speech_to_text(audio_data, language_code='en-IN')
            print("Source Text:", source_text)
            translated = translate_text(source_text, target_lang='hi')
            print("Translated Text:", translated)
            audio_output = text_to_speech_audio_bytes(translated, language_code='hi-IN')
            print("Playing translated audio...")
            play_audio_bytes(audio_output)
            time.sleep(0.5)  # Short pause before next recording
    except KeyboardInterrupt:
        print("\nExiting...")

if __name__ == "__main__":
    main()
