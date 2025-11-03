from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os 
from pathlib import Path 
import numpy as np
from ..models.checkerModel import tokenize_code, vectorize_codes, compute_similarity, plot_similarity_matrix
from ..models.ai_detector import AICodeDetector 

# --- DEFINE STATIC DIRECTORY PATHS FOR PLOTTING ---
# This ensures STATIC_DIR is correctly located for saving the similarity graph.
# Structure is: backend/app/routes/checkerRoute.py
APP_DIR = Path(__file__).resolve().parent.parent 
BACKEND_DIR = APP_DIR.parent                   
STATIC_DIR = BACKEND_DIR / "static"            
# --- END PATH DEFINITIONS ---


# Initialize the detector once globally (This is required for perform_analysis)
ai_detector = AICodeDetector() 
checkRouter = APIRouter()

class CodeRequest(BaseModel):
    codes: List[str]
    lang: str = "python"
    

def perform_analysis(code_dict: Dict[str, str], lang: str, static_dir: str) -> Dict[str, Any]:
    """
    CORE FUNCTION: Runs Plagiarism and AI checks, generating separated data structures 
    and the similarity graph.
    """
    code_names = list(code_dict.keys())
    codes = list(code_dict.values())

    # --- PART 1: Traditional Plagiarism Setup ---
    tokenized_codes = [tokenize_code(code, lang) for code in codes]
    tfidf_matrix = vectorize_codes(tokenized_codes)
    sim_matrix = compute_similarity(tfidf_matrix)
    
    traditional_results = [] 
    ai_results = []          
    num_codes = len(codes)

    # --- Generate Plot and Get URL ---
    image_path = plot_similarity_matrix(sim_matrix, code_names, static_dir) 
    traditional_graph_url = f"/static/{os.path.basename(image_path)}" 

    for i in range(num_codes):
        current_code = codes[i]
        
        # 1. Traditional Plagiarism Results
        sims = sim_matrix[i]
        sorted_idx = np.argsort(-sims)
        
        top_matches = []
        for j in sorted_idx[1:6]:  
            top_matches.append({
                "match_file": code_names[int(j)], 
                "similarity": round(float(sims[j]), 3) 
            })
        
        traditional_results.append({
            "file_name": code_names[i], 
            "top_matches": top_matches
        })
        
        # 2. AI Plagiarism Check Results
        ai_likelihood = ai_detector.predict_ai_likelihood(current_code)
        is_ai = ai_detector.is_ai_generated(current_code)
        
        # --- CRITICAL FIX: Explicitly cast boolean to Python's standard 'bool' type ---
        is_ai_python = bool(is_ai) 

        ai_results.append({
            "file_name": code_names[i],
            "is_ai_generated": is_ai_python, # Now using standard 'bool' type
            "ai_likelihood_score": ai_likelihood
        })

    # --- PART 3: Return Separated Structure ---
    return {
        "traditional_plagiarism": {
            "graph_url": traditional_graph_url,
            "details": traditional_results
        },
        "ai_check": {
            "details": ai_results
        }
    }


@checkRouter.post("/check")
def check_similarity(req: CodeRequest):
    """
    Handles similarity check for manually entered code snippets.
    This route now works for the "Check Snippets" button.
    """
    if len(req.codes) < 2:
        raise HTTPException(status_code=400, detail="Need at least two code snippets for comparison.")

    # 1. Convert list of codes into the dictionary format required by perform_analysis
    code_dict = {f"snippet_{i+1}": code for i, code in enumerate(req.codes)}
    
    try:
        # 2. Call the core analysis function, passing the static directory
        analysis_results = perform_analysis(
            code_dict=code_dict, 
            lang=req.lang, 
            static_dir=STATIC_DIR # Pass the defined STATIC_DIR
        )
        return analysis_results
    except Exception as e:
        # Catch any errors during processing (e.g., empty code, ML error)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")