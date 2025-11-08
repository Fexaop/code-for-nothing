from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, File, UploadFile
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import whisper
import os
import shutil

app = FastAPI(
    title="Accessibility & Assistive Technologies API",
    description="An API for voice-to-text conversion, screen reading, and other inclusive learning tools.",
    version="0.2.0",
)

# Create a temporary directory for audio files
TEMP_DIR = "temp_audio"
if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)

templates = Jinja2Templates(directory="templates")

# Load the Whisper model (tiny is fastest)
model = whisper.load_model("tiny")

@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/voice-to-text/", summary="Convert audio to text")
async def voice_to_text(file: UploadFile = File(..., description="Audio file to be transcribed.")):
    """
    This endpoint receives an audio file and returns the transcribed text.
    """
    temp_file_path = os.path.join(TEMP_DIR, file.filename)
    try:
        with open(temp_file_path, "wb") as buffer:
            buffer.write(await file.read())
        result = model.transcribe(temp_file_path, fp16=False)
        return {"transcription": result["text"]}
    except Exception as e:
        return {"error": f"An error occurred: {str(e)}"}
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.websocket("/ws/transcribe")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Receive complete audio file from the client
            audio_data = await websocket.receive_bytes()
            # Save the audio data to a temporary file
            temp_audio_path = os.path.join(TEMP_DIR, f"temp_audio_{id(websocket)}.webm")
            with open(temp_audio_path, "wb") as f:
                f.write(audio_data)
            try:
                # Transcribe the audio file
                result = model.transcribe(temp_audio_path, fp16=False)
                transcription = result["text"].strip()
                # Send the transcription back to the client
                if transcription:
                    await websocket.send_text(transcription)
            except Exception as e:
                print(f"Transcription error: {e}")
            finally:
                # Clean up the temporary file
                if os.path.exists(temp_audio_path):
                    os.remove(temp_audio_path)
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        await websocket.close()