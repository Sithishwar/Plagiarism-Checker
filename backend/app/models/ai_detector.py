import numpy as np
import re
import ast          # Standard Python library for code structure analysis
import os           # For file path handling
import joblib       # Library for loading the saved scikit-learn model
from sklearn.base import BaseEstimator, ClassifierMixin # Base classes for dummy model (if needed)

# Define the path to the saved model file
# It assumes 'ai_classifier.joblib' is saved one directory level above 'app/models' (i.e., in the 'backend' folder)
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ai_classifier.joblib')

# --- DUMMY CLASSIFIER (KEEP THIS IF YOU HAVEN'T TRAINED YOUR MODEL YET) ---
# NOTE: This placeholder model is for development purposes only.
class DummyClassifier(BaseEstimator, ClassifierMixin):
    def fit(self, X, y=None): return self
    def predict_proba(self, X):
        # Default behavior: flags code if it is highly commented or structured
        comment_ratio = X[0][0]
        if comment_ratio > 0.15: # Simple heuristic to demonstrate model influence
             return np.array([[0.1, 0.9]]) # 90% AI likelihood
        return np.array([[0.95, 0.05]]) # 5% AI likelihood
# --------------------------------------------------------------------------


class AICodeDetector:
    """
    Detects AI code based on robust structural feature engineering and loading
    a pre-trained scikit-learn classifier.
    """
    
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(AICodeDetector, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        try:
            print("Loading Feature-Based AI Code Detector...")
            # --- CRITICAL STEP: Load the real trained model here ---
            # If the model file exists, load it.
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
                print(f"Feature-Based Detector loaded successfully from {MODEL_PATH}.")
            else:
                # Fallback to dummy model if training hasn't been done yet
                print(f"WARNING: Model file not found at {MODEL_PATH}. Using Dummy Classifier.")
                self.model = DummyClassifier()
                
        except Exception as e:
            print(f"CRITICAL ERROR: Initialization failed: {e}")
            self.model = None

    def extract_features(self, code: str) -> np.ndarray:
        """Calculates robust structural features of the code using AST."""
        
        # --- Feature 1: Comment Ratio ---
        lines = code.split('\n')
        total_lines = len(lines)
        comment_lines = sum(1 for line in lines if line.strip().startswith('#') or line.strip().startswith('//'))
        comment_ratio = comment_lines / total_lines if total_lines else 0
        
        # --- Feature 2: Keyword Ratio (AI favors standard loops/conditionals) ---
        keywords = re.findall(r'\b(if|else|for|while|try|except|def|class|import|return)\b', code)
        tokens = re.findall(r'\w+|\S', code)
        keyword_ratio = len(keywords) / len(tokens) if tokens else 0

        # --- Feature 3 & 4: Identifier Analysis ---
        identifiers = re.findall(r'\b[_a-zA-Z][_a-zA-Z0-9]*\b', code)
        
        if identifiers:
            # Feature 3: Average Identifier Length (AI tends to be higher)
            avg_id_length = np.mean([len(id) for id in identifiers])
            # Feature 4: Unique Identifier Ratio
            unique_id_ratio = len(set(identifiers)) / len(identifiers)
        else:
            avg_id_length = 0
            unique_id_ratio = 0
            
        # --- Feature 5: Cyclomatic Complexity Proxy (Nesting Depth) ---
        max_depth = 0
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.If, ast.For, ast.While, ast.Try)):
                    max_depth += 1 
            complexity_proxy = max_depth / len(lines) if len(lines) > 0 else 0
        except:
            complexity_proxy = 0

        features = [
            comment_ratio,
            keyword_ratio,
            unique_id_ratio,
            avg_id_length,
            complexity_proxy
        ]
        
        # Features must be returned as a 2D array for the scikit-learn model
        return np.array([features]) 

    def predict_ai_likelihood(self, code: str) -> float:
        if self.model is None or not code.strip():
            return 0.0 

        features = self.extract_features(code)
        
        try:
            # Predict probability. Output is [prob_human, prob_AI]
            probabilities = self.model.predict_proba(features)[0]
            ai_likelihood = probabilities[1] 
        except Exception as e:
            print(f"Prediction Error: {e}")
            return 0.0

        return round(ai_likelihood, 4)

    def is_ai_generated(self, code: str) -> bool:
        """Flags AI if likelihood exceeds 0.5 (standard classification threshold)."""
        likelihood = self.predict_ai_likelihood(code)
        return likelihood >= 0.5