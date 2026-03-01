import os
import uuid
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from api.sarvam_client import SarvamClient
from utils.audio_utils import validate_audio, convert_to_wav
from utils.config import SUPPORTED_LANGUAGES, DEFAULT_SPEAKER

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# In-memory task status
tasks = {}

# Directories
UPLOAD_DIR = "data/uploads"
OUTPUT_DIR = "data/outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

sarvam_client = SarvamClient()

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

@app.post("/convert")
async def convert_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    source_lang: str = Form(...),
    target_lang: str = Form(...)
):
    if not validate_audio(file.filename):
        raise HTTPException(status_code=400, detail="Unsupported audio format")
    
    if source_lang not in SUPPORTED_LANGUAGES or target_lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported language")

    task_id = str(uuid.uuid4())
    input_path = os.path.join(UPLOAD_DIR, f"{task_id}_{file.filename}")
    
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    tasks[task_id] = {"status": "processing", "progress": 10}
    
    background_tasks.add_task(process_speech_to_speech, task_id, input_path, source_lang, target_lang)
    
    return {"task_id": task_id}

@app.get("/status/{task_id}")
async def get_status(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

@app.get("/download/{task_id}")
async def download_audio(task_id: str):
    if task_id not in tasks or tasks[task_id]["status"] != "completed":
        raise HTTPException(status_code=404, detail="File not found or processing not complete")
    
    file_path = tasks[task_id]["output_path"]
    return FileResponse(file_path, media_type="audio/wav", filename=f"converted_{task_id}.wav")

async def process_speech_to_speech(task_id, input_path, source_lang, target_lang):
    try:
        # 1. Convert to WAV for STT
        tasks[task_id]["progress"] = 20
        wav_path = input_path + ".wav"
        if not convert_to_wav(input_path, wav_path):
            tasks[task_id].update({"status": "failed", "error": "Audio conversion failed"})
            return

        tasks[task_id]["progress"] = 40
        # 2. Call Sarvam API
        audio_content, error = sarvam_client.speech_to_speech(wav_path, source_lang, target_lang)
        
        if error:
            tasks[task_id].update({"status": "failed", "error": error})
            return
        
        tasks[task_id]["progress"] = 90
        # 3. Save output
        output_path = os.path.join(OUTPUT_DIR, f"{task_id}_output.wav")
        with open(output_path, "wb") as f:
            f.write(audio_content)
            
        tasks[task_id].update({
            "status": "completed",
            "progress": 100,
            "output_path": output_path
        })
        
    except Exception as e:
        tasks[task_id].update({"status": "failed", "error": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
