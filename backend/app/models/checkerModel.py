import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import matplotlib.pyplot as plt # <-- NEW IMPORT
import os
import time # <-- NEW IMPORT


def tokenize_code(code, lang=None):
    """
    Tokenizes code, normalizes identifiers/numbers/strings, and removes comments.
    (Existing Code)
    """
    # Remove single-line comments
    if lang in ["python"]:
        code = re.sub(r'#.*', '', code)
    if lang in ["c", "cpp", "java", "js"]:
        code = re.sub(r'//.*', '', code)
        
    # Remove multi-line comments (all languages that support /* */)
    code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
    
    # Replace identifiers (variables, functions, class names)
    code = re.sub(r'\b[_a-zA-Z][_a-zA-Z0-9]*\b', 'VAR', code)
    
    # Replace numbers
    code = re.sub(r'\b\d+\b', 'NUM', code)
    
    # Replace string literals
    code = re.sub(r'(["\'])(?:(?=(\\?))\2.)*?\1', 'STR', code)
    
    # Split code into tokens
    tokens = re.findall(r'\w+|\S', code)
    
    return ' '.join(tokens)


def vectorize_codes(tokenized_codes):
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(tokenized_codes)
    return tfidf_matrix

def compute_similarity(tfidf_matrix):
    return cosine_similarity(tfidf_matrix)


def plot_similarity_matrix(sim_matrix, code_names, static_dir):
    """
    Generates a heatmap of the cosine similarity matrix and saves it 
    to the specified static directory. (NEW FUNCTION)
    """
    
    timestamp = int(time.time())
    file_name = f"similarity_heatmap_{timestamp}.png"
    save_path = os.path.join(static_dir, file_name)
    
    # Plotting setup
    fig, ax = plt.subplots(figsize=(10, 8))
    cax = ax.matshow(sim_matrix, cmap='viridis')
    fig.colorbar(cax)

    # Set axis ticks and labels
    ax.set_xticks(range(len(code_names)))
    ax.set_yticks(range(len(code_names)))
    
    # Use shortened labels for readability
    short_names = [os.path.basename(name) for name in code_names]
    ax.set_xticklabels(short_names, rotation=90, ha='center')
    ax.set_yticklabels(short_names)

    # Add text annotations for similarity scores
    for (i, j), val in np.ndenumerate(sim_matrix):
        ax.text(j, i, f'{val:.2f}', ha='center', va='center', color='white', fontsize=8)

    plt.title('Code Similarity Matrix (TF-IDF Cosine Similarity)')
    plt.tight_layout()
    
    # Save the file
    plt.savefig(save_path)
    plt.close(fig) 
    
    return save_path