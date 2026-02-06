Code Plagiarism & AI Detector

It is a full-stack web application that detects code plagiarism and AI-generated code using similarity analysis and AI-based heuristics. It supports both code snippets and ZIP file uploads for bulk analysis.

Features

Code plagiarism detection using TF-IDF + Cosine Similarity

Similarity heatmap visualization

Top matching files with similarity percentages

AI code detection (Human-Written vs AI-Generated)

ZIP upload for multi-file comparison

REST API built with FastAPI

Tech Stack

Frontend: React.js, JavaScript, CSS

Backend: FastAPI, Python, Uvicorn

Analysis: NLP, TF-IDF, Cosine Similarity





Code Similarity Heatmap

<img width="1000" height="800" alt="image" src="https://github.com/user-attachments/assets/23a0a6a9-f770-4904-bef4-89cabdb00517" />


How to Run
python -m venv back
back\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload


API Docs:
http://127.0.0.1:8000/docs


output
<img width="1882" height="912" alt="image" src="https://github.com/user-attachments/assets/62b6b109-dbf6-4089-87f2-4422618bb098" />
<img width="1882" height="920" alt="image" src="https://github.com/user-attachments/assets/9bf0ac91-1e63-42a0-a1e1-315c6671989b" />
