import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_BASE_URL = "https://api.sarvam.ai"

class SarvamClient:
    def __init__(self, api_key=SARVAM_API_KEY):
        self.api_key = api_key
        self.headers = {
            "api-subscription-key": self.api_key
        }

    def speech_to_text(self, audio_path, language_code="hi-IN"):
        """
        Converts speech to text using Sarvam STT API.
        """
        url = f"{SARVAM_BASE_URL}/speech-to-text"
        
        with open(audio_path, "rb") as f:
            files = {
                'file': (os.path.basename(audio_path), f, 'audio/wav')
            }
            data = {
                'language_code': language_code,
                'model': 'saaras:v3'
            }
            
            response = requests.post(url, headers=self.headers, files=files, data=data)
            
        if response.status_code == 200:
            return response.json().get("transcript")
        else:
            print(f"STT Error: {response.status_code} - {response.text}")
            return None

    def translate(self, text, source_language_code, target_language_code):
        """
        Translates text using Sarvam Translation API.
        """
        url = f"{SARVAM_BASE_URL}/translate"
        
        payload = {
            "input": text,
            "source_language_code": source_language_code,
            "target_language_code": target_language_code,
            "speaker_gender": "Female" # Default
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        
        if response.status_code == 200:
            return response.json().get("translated_text")
        else:
            print(f"Translation Error: {response.status_code} - {response.text}")
            return None

    def text_to_speech(self, text, target_language_code, speaker="ritu"):
        """
        Converts text to speech using Sarvam TTS API.
        """
        url = f"{SARVAM_BASE_URL}/text-to-speech"
        
        payload = {
            "inputs": [text],
            "target_language_code": target_language_code,
            "speaker": speaker,
            "model": "bulbul:v3",
            "speech_sample_rate": 24000,
            "enable_preprocessing": True
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        
        if response.status_code == 200:
            audio_base64 = response.json().get("audios", [None])[0]
            if audio_base64:
                return base64.b64decode(audio_base64)
        else:
            print(f"TTS Error: {response.status_code} - {response.text}")
            return None

    def speech_to_speech(self, audio_path, source_language_code, target_language_code, speaker="ritu"):
        """
        Full pipeline: STT -> Translate -> TTS.
        """
        # 1. STT
        transcript = self.speech_to_text(audio_path, source_language_code)
        if not transcript:
            return None, "STT failed"
        
        # 2. Translate
        translated_text = self.translate(transcript, source_language_code, target_language_code)
        if not translated_text:
            return None, "Translation failed"
        
        # 3. TTS
        audio_content = self.text_to_speech(translated_text, target_language_code, speaker)
        if not audio_content:
            return None, "TTS failed"
            
        return audio_content, None
