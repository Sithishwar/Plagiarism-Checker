import numpy as np
import re
import ast
import os
import joblib
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.preprocessing import StandardScaler

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ai_classifier.joblib')
SCALER_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ai_scaler.joblib')

class DummyClassifier(BaseEstimator, ClassifierMixin):
    def fit(self, X, y=None): 
        return self
    def predict_proba(self, X):
        comment_ratio = X[0][0]
        return np.array([[0.1, 0.9]]) if comment_ratio > 0.15 else np.array([[0.95, 0.05]])


class AICodeDetector:
    """
    Enhanced AI code detector with 10 robust features.
    """
    
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(AICodeDetector, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        try:
            print("Loading Enhanced AI Code Detector...")
            
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
                print(f"✓ Model loaded from {MODEL_PATH}")
            else:
                print(f"⚠ WARNING: Model not found. Using Dummy Classifier.")
                self.model = DummyClassifier()
            
            if os.path.exists(SCALER_PATH):
                self.scaler = joblib.load(SCALER_PATH)
                print(f"✓ Scaler loaded from {SCALER_PATH}")
            else:
                print(f"⚠ WARNING: Scaler not found.")
                self.scaler = None
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
            self.model = None
            self.scaler = None

    def extract_features(self, code: str) -> np.ndarray:
        """
        Extracts 10 enhanced features from code.
        
        Features:
        1. Comment Ratio - Lines starting with #
        2. Average Line Length - Verbosity indicator
        3. Inline Comment Ratio - Mid-line comments
        4. Has Docstring - Triple quote presence
        5. Try-Except Ratio - Error handling wrapping
        6. Function Definition Ratio - Code structure
        7. Average Variable Length - Descriptive naming
        8. Blank Line Ratio - Spacing for readability
        9. Print Density - Debug statements
        10. Complexity Ratio - Control flow density
        """
        
        if not code or not code.strip():
            return np.array([[0.0] * 10])
        
        lines = code.split('\n')
        total_lines = len(lines)
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Feature 1: Comment Ratio
        comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
        comment_ratio = comment_lines / total_lines if total_lines > 0 else 0
        
        # Feature 2: Average Line Length
        avg_line_length = np.mean([len(line) for line in non_empty_lines]) if non_empty_lines else 0
        
        # Feature 3: Inline Comment Ratio
        inline_comments = sum(1 for line in lines if '#' in line and not line.strip().startswith('#'))
        inline_comment_ratio = inline_comments / total_lines if total_lines > 0 else 0
        
        # Feature 4: Docstring Presence
        has_docstring = 1 if '"""' in code or "'''" in code else 0
        
        # Feature 5: Try-Except Ratio
        try_count = code.count('try:')
        try_ratio = try_count / total_lines if total_lines > 0 else 0
        
        # Feature 6: Function Definition Ratio
        func_count = len(re.findall(r'\bdef\s+\w+', code))
        func_ratio = func_count / total_lines if total_lines > 0 else 0
        
        # Feature 7: Variable Name Length
        var_names = re.findall(r'\b[a-z_][a-z0-9_]*\b', code)
        avg_var_length = np.mean([len(v) for v in var_names]) if var_names else 0
        
        # Feature 8: Blank Line Ratio
        blank_lines = sum(1 for line in lines if not line.strip())
        blank_ratio = blank_lines / total_lines if total_lines > 0 else 0
        
        # Feature 9: Print Statement Density
        print_count = len(re.findall(r'\bprint\s*\(', code))
        print_density = print_count / total_lines if total_lines > 0 else 0
        
        # Feature 10: Complexity
        complexity = 0
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.ExceptHandler)):
                    complexity += 1
        except:
            complexity = code.count('if ') + code.count('for ') + code.count('while ')
        
        complexity_ratio = complexity / total_lines if total_lines > 0 else 0
        
        features = [
            comment_ratio,
            avg_line_length,
            inline_comment_ratio,
            has_docstring,
            try_ratio,
            func_ratio,
            avg_var_length,
            blank_ratio,
            print_density,
            complexity_ratio
        ]
        
        return np.array([features])

    def predict_ai_likelihood(self, code: str) -> float:
        """Predicts AI generation likelihood (0.0 to 1.0)"""
        if self.model is None or not code.strip():
            return 0.0
        
        try:
            features = self.extract_features(code)
            
            if self.scaler is not None:
                features = self.scaler.transform(features)
            
            probabilities = self.model.predict_proba(features)[0]
            ai_likelihood = probabilities[1]
            
            return round(float(ai_likelihood), 4)
            
        except Exception as e:
            print(f"❌ Prediction error: {e}")
            return 0.0

    def is_ai_generated(self, code: str, threshold: float = 0.5) -> bool:
        """Determines if code is AI-generated"""
        likelihood = self.predict_ai_likelihood(code)
        return likelihood >= threshold
    
    def get_detailed_analysis(self, code: str) -> dict:
        """Returns detailed analysis with feature breakdown"""
        features = self.extract_features(code)[0]
        likelihood = self.predict_ai_likelihood(code)
        is_ai = self.is_ai_generated(code)
        
        feature_names = [
            'Comment Ratio',
            'Avg Line Length',
            'Inline Comment Ratio',
            'Has Docstring',
            'Try-Except Ratio',
            'Function Ratio',
            'Avg Variable Length',
            'Blank Line Ratio',
            'Print Density',
            'Complexity Ratio'
        ]
        
        return {
            'is_ai_generated': bool(is_ai),
            'ai_likelihood_score': likelihood,
            'features': {name: float(value) for name, value in zip(feature_names, features)},
            'verdict': 'AI-Generated' if is_ai else 'Human-Written'
        }