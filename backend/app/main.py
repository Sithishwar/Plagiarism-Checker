import os
import zipfile
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from werkzeug.utils import secure_filename
from pathlib import Path
from typing import Dict, Any

from .routes.checkerRoute import checkRouter, perform_analysis # <-- UPDATED IMPORT
# CodeRequest is not needed here as we use code_dict directly

app = FastAPI(title="Duplzyer Project - cadodeep")

# --- CORS Configuration (Keep this for frontend connectivity) ---
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:8000", # Allow the backend port for testing
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Directory Setup ---
APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent 
STATIC_DIR = BACKEND_DIR / "static" # Where graphs are saved
UPLOADS_DIR = BACKEND_DIR / 'uploads'
EXTRACTED_DIR = BACKEND_DIR / 'extracted_files'

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(EXTRACTED_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.post("/upload-zip", response_model=Dict[str, Any])
def upload_zip_and_check_similarity(zipfile_upload: UploadFile = File(..., alias="zipfile")):
    """
    Handles uploading, extracting, reading, and performing unified analysis.
    """
    if not zipfile_upload.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a .zip file.")

    filename = secure_filename(zipfile_upload.filename)
    zip_path = os.path.join(UPLOADS_DIR, filename)
    
    code_dict = {} 
    extraction_path = ""

    try:
        # --- 1. Save and Extract ZIP ---
        with open(zip_path, "wb") as buffer:
            shutil.copyfileobj(zipfile_upload.file, buffer)

        output_dir_name = os.path.splitext(filename)[0]
        extraction_path = os.path.join(EXTRACTED_DIR, output_dir_name)
        
        if os.path.exists(extraction_path):
             shutil.rmtree(extraction_path)
        os.makedirs(extraction_path, exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extraction_path)
        
        # --- 2. Read Extracted Codes ---
        for root, _, files in os.walk(extraction_path):
             for f_name in files:
                if f_name.endswith(('.py', '.java', '.c', '.cpp', '.js', '.txt')):
                    try:
                        file_path = os.path.join(root, f_name)
                        relative_file_name = os.path.relpath(file_path, extraction_path)
                        with open(file_path, 'r', encoding='utf-8') as f:
                             code_dict[relative_file_name] = f.read()
                    except Exception as e:
                        print(f"Warning: Could not read file {f_name}. Error: {e}")

        if len(code_dict) < 2:
            raise HTTPException(status_code=400, detail=f"ZIP file must contain at least 2 readable code files. Found {len(code_dict)}.")

        # --- 3. Run Unified Analysis (AI Check and Plagiarism) ---
        # PASS STATIC_DIR FOR PLOTTING
        analysis_results = perform_analysis(code_dict=code_dict, lang="python", static_dir=STATIC_DIR) 
        
        return analysis_results

    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"An error occurred: {e}")
        if os.path.exists(extraction_path):
            shutil.rmtree(extraction_path)
        raise HTTPException(status_code=500, detail=f"An error occurred while processing the file: {e}")

    finally:
        zipfile_upload.file.close()
        if os.path.exists(zip_path):
            os.remove(zip_path)


app.include_router(checkRouter)

@app.get("/")
def home():
    return {"message": "Welcome to the Duplzyer API! Plagiarism and AI analysis is integrated."}