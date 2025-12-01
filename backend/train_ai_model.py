import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import joblib
import os
import re
import ast

# ============================================================================
# ENHANCED FEATURE EXTRACTOR (Standalone - no dependency on ai_detector)
# ============================================================================

def extract_enhanced_features(code: str) -> list:
    """Extract 10 robust features from code"""
    
    if not code or not code.strip():
        return [0.0] * 10
    
    lines = code.split('\n')
    total_lines = len(lines)
    non_empty_lines = [line for line in lines if line.strip()]
    
    # Feature 1: Comment Ratio (AI over-comments)
    comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
    comment_ratio = comment_lines / total_lines if total_lines > 0 else 0
    
    # Feature 2: Average Line Length (AI tends to be more verbose)
    avg_line_length = np.mean([len(line) for line in non_empty_lines]) if non_empty_lines else 0
    
    # Feature 3: Inline Comment Ratio (AI adds explanatory comments)
    inline_comments = sum(1 for line in lines if '#' in line and not line.strip().startswith('#'))
    inline_comment_ratio = inline_comments / total_lines if total_lines > 0 else 0
    
    # Feature 4: Docstring Presence (AI loves docstrings)
    has_docstring = 1 if '"""' in code or "'''" in code else 0
    
    # Feature 5: Try-Except Ratio (AI wraps everything)
    try_count = code.count('try:')
    try_ratio = try_count / total_lines if total_lines > 0 else 0
    
    # Feature 6: Function Definition Ratio
    func_count = len(re.findall(r'\bdef\s+\w+', code))
    func_ratio = func_count / total_lines if total_lines > 0 else 0
    
    # Feature 7: Variable Name Length (AI uses descriptive names)
    var_names = re.findall(r'\b[a-z_][a-z0-9_]*\b', code)
    avg_var_length = np.mean([len(v) for v in var_names]) if var_names else 0
    
    # Feature 8: Blank Line Ratio (AI adds spacing for readability)
    blank_lines = sum(1 for line in lines if not line.strip())
    blank_ratio = blank_lines / total_lines if total_lines > 0 else 0
    
    # Feature 9: Print Statement Density (AI adds debug prints)
    print_count = len(re.findall(r'\bprint\s*\(', code))
    print_density = print_count / total_lines if total_lines > 0 else 0
    
    # Feature 10: Complexity (Cyclomatic complexity proxy)
    complexity = 0
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.ExceptHandler)):
                complexity += 1
    except:
        complexity = code.count('if ') + code.count('for ') + code.count('while ')
    
    complexity_ratio = complexity / total_lines if total_lines > 0 else 0
    
    return [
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

# ============================================================================
# MASSIVE EXPANDED DATASET (100+ samples)
# ============================================================================

# HUMAN-WRITTEN CODE (50+ samples - realistic, terse, minimal comments)
human_codes = [
    # Simple and compact
    "def add(a,b):\n    return a+b",
    "x=5\ny=10\nprint(x+y)",
    "for i in range(10):\n    print(i)",
    "lst=[1,2,3]\nprint(sum(lst))",
    
    # Real human patterns - NO explanatory comments
    "def fib(n):\n    a,b=0,1\n    for _ in range(n):\n        a,b=b,a+b\n    return a",
    
    "class Dog:\n    def __init__(self,name):\n        self.name=name\n    def bark(self):\n        return 'Woof'",
    
    "data={'a':1,'b':2}\nfor k,v in data.items():\n    print(k,v)",
    
    # List comprehensions (human shorthand)
    "squares=[x**2 for x in range(10)]",
    "evens=[x for x in range(20) if x%2==0]",
    
    # Lambda functions
    "f=lambda x:x*2\nprint(f(5))",
    
    # Quick file ops
    "with open('f.txt') as f:\n    data=f.read()",
    
    # Terse error handling
    "try:\n    x=int(input())\nexcept:\n    x=0",
    
    # Dictionary operations
    "d={}\nd['key']='val'\nprint(d.get('key','default'))",
    
    # String manipulation
    "s='hello world'\nprint(s.upper().split())",
    
    # Set operations
    "s1={1,2,3}\ns2={3,4,5}\nprint(s1&s2)",
    
    # Generator
    "def gen(n):\n    for i in range(n):\n        yield i*2",
    
    # Decorator
    "def deco(f):\n    def wrap(*a):\n        return f(*a)\n    return wrap",
    
    # Class properties
    "class C:\n    def __init__(self,x):\n        self._x=x\n    @property\n    def x(self):\n        return self._x",
    
    # Real-world snippet 1: JSON handling (compact)
    "import json\ndata=json.load(open('f.json'))\nprint(data['key'])",
    
    # Real-world snippet 2: List processing
    "nums=[1,2,3,4,5]\nresult=list(filter(lambda x:x>2,nums))\nprint(result)",
    
    # Real-world snippet 3: Dictionary comprehension
    "words=['a','bb','ccc']\nlengths={w:len(w) for w in words}",
    
    # Real-world snippet 4: Multiple returns
    "def minmax(lst):\n    return min(lst),max(lst)",
    
    # Real-world snippet 5: Zip usage
    "names=['a','b']\nages=[1,2]\nfor n,a in zip(names,ages):\n    print(n,a)",
    
    # Real-world snippet 6: Enumerate
    "lst=['x','y','z']\nfor i,val in enumerate(lst):\n    print(i,val)",
    
    # Real-world snippet 7: Any/All
    "nums=[2,4,6]\nif all(x%2==0 for x in nums):\n    print('all even')",
    
    # Real-world snippet 8: defaultdict
    "from collections import defaultdict\nd=defaultdict(list)\nd['k'].append(1)",
    
    # Real-world snippet 9: Counter
    "from collections import Counter\nc=Counter(['a','b','a'])\nprint(c['a'])",
    
    # Real-world snippet 10: Sort with key
    "data=[{'n':'a','v':2},{'n':'b','v':1}]\ndata.sort(key=lambda x:x['v'])",
    
    # More realistic patterns
    "import math\nr=math.sqrt(16)\nprint(r)",
    
    "def factorial(n):\n    return 1 if n==0 else n*factorial(n-1)",
    
    "def is_prime(n):\n    if n<2:return False\n    for i in range(2,int(n**0.5)+1):\n        if n%i==0:return False\n    return True",
    
    "class Point:\n    def __init__(self,x,y):\n        self.x=x\n        self.y=y",
    
    "import random\nnum=random.randint(1,100)\nprint(num)",
    
    "def reverse(s):\n    return s[::-1]",
    
    "matrix=[[1,2],[3,4]]\nflat=[x for row in matrix for x in row]",
    
    "def merge(l1,l2):\n    return sorted(l1+l2)",
    
    "prices={'apple':1,'banana':2}\ntotal=sum(prices.values())",
    
    "nums=[1,2,3]\ndoubled=list(map(lambda x:x*2,nums))",
    
    "def swap(a,b):\n    return b,a",
    
    "s='test'\nif s.isalpha():\n    print('alpha')",
    
    "arr=list(range(10))\nprint(arr[::2])",
    
    "def avg(lst):\n    return sum(lst)/len(lst) if lst else 0",
    
    "text='hello'\nfreq={c:text.count(c) for c in set(text)}",
    
    "import os\nif os.path.exists('f.txt'):\n    os.remove('f.txt')",
    
    "def chunks(lst,n):\n    for i in range(0,len(lst),n):\n        yield lst[i:i+n]",
    
    "n=5\nfact=1\nfor i in range(1,n+1):\n    fact*=i",
    
    "vals=[1,None,3]\nclean=[v for v in vals if v is not None]",
    
    "s='a,b,c'\nparts=s.split(',')",
]

# AI-GENERATED CODE (50+ samples - verbose, over-commented, explanatory)
ai_codes = [
    # Classic AI pattern: over-explained simple code
    """# Function to add two numbers
# Parameters: a, b (integers)
# Returns: sum of a and b
def add_numbers(a, b):
    # Calculate the sum
    result = a + b
    # Return the result
    return result""",
    
    """# Loop through numbers 0 to 9
# Print each number
for i in range(10):
    # Print current number
    print(i)""",
    
    """# Import JSON module for handling JSON data
import json

# Define the file path
FILE = "data.json"

# Function to load data from file
def load_data():
    # Try to open and read the file
    try:
        # Open file in read mode
        with open(FILE, "r") as f:
            # Load and return JSON data
            return json.load(f)
    # Handle file not found error
    except:
        # Return empty list if file doesn't exist
        return []""",
    
    """# Function to save data to JSON file
# Parameter: data (list or dict)
def save_data(data):
    # Open file in write mode
    with open(FILE, "w") as f:
        # Write data to file with indentation
        json.dump(data, f, indent=4)""",
    
    """# Class to represent a Dog
class Dog:
    # Constructor method
    def __init__(self, name):
        # Initialize name attribute
        self.name = name
    
    # Method to make dog bark
    def bark(self):
        # Return bark sound
        return 'Woof'""",
    
    """# Function to calculate fibonacci number
# Input: n (position in sequence)
# Output: fibonacci number at position n
def fibonacci(n):
    # Initialize first two numbers
    a, b = 0, 1
    # Loop n times
    for _ in range(n):
        # Update values
        a, b = b, a + b
    # Return result
    return a""",
    
    """# Dictionary with sample data
data = {'a': 1, 'b': 2}

# Iterate through key-value pairs
for key, value in data.items():
    # Print each pair
    print(key, value)""",
    
    """# List comprehension to create squares
# Takes numbers from 0 to 9
# Squares each number
squares = [x**2 for x in range(10)]""",
    
    """# Lambda function to double a number
# Input: x
# Output: x multiplied by 2
f = lambda x: x * 2

# Test the function
print(f(5))""",
    
    """# File reading operation
# Opens file and reads content
with open('file.txt') as f:
    # Read all data
    data = f.read()""",
    
    """# Error handling example
try:
    # Try to convert input to integer
    x = int(input())
# Catch any exception
except:
    # Set default value
    x = 0""",
    
    """# Function to check if number is prime
# Input: n (integer to check)
# Output: boolean (True if prime)
def is_prime(n):
    # Check if less than 2
    if n < 2:
        # Not prime
        return False
    # Loop through potential divisors
    for i in range(2, int(n**0.5) + 1):
        # Check if divisible
        if n % i == 0:
            # Not prime
            return False
    # Is prime
    return True""",
    
    """# Import math module for mathematical operations
import math

# Calculate square root of 16
result = math.sqrt(16)

# Print the result
print(result)""",
    
    """# Factorial function using recursion
# Input: n (non-negative integer)
# Output: factorial of n
def factorial(n):
    # Base case: factorial of 0 is 1
    if n == 0:
        return 1
    # Recursive case
    else:
        # Multiply n by factorial of n-1
        return n * factorial(n - 1)""",
    
    """# Create empty dictionary
d = {}

# Add key-value pair
d['key'] = 'value'

# Retrieve and print value
print(d.get('key', 'default'))""",
    
    """# String manipulation example
# Define a string
s = 'hello world'

# Convert to uppercase and split
print(s.upper().split())""",
    
    """# Set operations demonstration
# Create first set
s1 = {1, 2, 3}

# Create second set
s2 = {3, 4, 5}

# Print intersection
print(s1 & s2)""",
    
    """# Generator function
# Yields doubled values
def gen(n):
    # Loop through range
    for i in range(n):
        # Yield doubled value
        yield i * 2""",
    
    """# Decorator example
# Wraps function
def deco(f):
    # Wrapper function
    def wrap(*args):
        # Call original function
        return f(*args)
    # Return wrapper
    return wrap""",
    
    """# Class with property decorator
class C:
    # Constructor
    def __init__(self, x):
        # Initialize private attribute
        self._x = x
    
    # Property getter
    @property
    def x(self):
        # Return private attribute
        return self._x""",
    
    """# JSON data loading
# Import json module
import json

# Load data from file
data = json.load(open('file.json'))

# Print specific key
print(data['key'])""",
    
    """# List filtering example
# Define list of numbers
nums = [1, 2, 3, 4, 5]

# Filter numbers greater than 2
result = list(filter(lambda x: x > 2, nums))

# Print filtered result
print(result)""",
    
    """# Dictionary comprehension
# List of words
words = ['a', 'bb', 'ccc']

# Create dictionary mapping words to lengths
lengths = {w: len(w) for w in words}""",
    
    """# Function returning multiple values
# Input: list of numbers
# Output: minimum and maximum
def minmax(lst):
    # Return tuple of min and max
    return min(lst), max(lst)""",
    
    """# Zip function example
# List of names
names = ['Alice', 'Bob']

# List of ages
ages = [25, 30]

# Iterate through paired values
for name, age in zip(names, ages):
    # Print each pair
    print(name, age)""",
    
    """# Enumerate example
# List of items
lst = ['x', 'y', 'z']

# Loop with index
for i, val in enumerate(lst):
    # Print index and value
    print(i, val)""",
    
    """# Check if all numbers are even
# List of numbers
nums = [2, 4, 6]

# Use all() function
if all(x % 2 == 0 for x in nums):
    # Print message
    print('all even')""",
    
    """# Import defaultdict from collections
from collections import defaultdict

# Create defaultdict with list factory
d = defaultdict(list)

# Append to list
d['key'].append(1)""",
    
    """# Import Counter from collections
from collections import Counter

# Count occurrences
c = Counter(['a', 'b', 'a'])

# Print count of 'a'
print(c['a'])""",
    
    """# Sort list of dictionaries
# List of items
data = [{'name': 'a', 'value': 2}, {'name': 'b', 'value': 1}]

# Sort by value key
data.sort(key=lambda x: x['value'])""",
    
    """# Import random module
import random

# Generate random number between 1 and 100
num = random.randint(1, 100)

# Print the number
print(num)""",
    
    """# Function to reverse a string
# Input: s (string)
# Output: reversed string
def reverse(s):
    # Use slicing to reverse
    return s[::-1]""",
    
    """# Flatten 2D matrix
# Define matrix
matrix = [[1, 2], [3, 4]]

# Use list comprehension to flatten
flat = [x for row in matrix for x in row]""",
    
    """# Merge two sorted lists
# Input: two lists
# Output: merged sorted list
def merge(l1, l2):
    # Concatenate and sort
    return sorted(l1 + l2)""",
    
    """# Calculate total price
# Dictionary of prices
prices = {'apple': 1, 'banana': 2}

# Sum all values
total = sum(prices.values())""",
    
    """# Double all numbers using map
# List of numbers
nums = [1, 2, 3]

# Apply lambda to double each
doubled = list(map(lambda x: x * 2, nums))""",
    
    """# Function to swap two values
# Input: a, b
# Output: b, a
def swap(a, b):
    # Return in swapped order
    return b, a""",
    
    """# Check if string is alphabetic
# Define string
s = 'test'

# Check if all characters are alphabetic
if s.isalpha():
    # Print message
    print('alpha')""",
    
    """# Array slicing example
# Create array of numbers 0-9
arr = list(range(10))

# Print every second element
print(arr[::2])""",
    
    """# Calculate average of list
# Input: list of numbers
# Output: average
def avg(lst):
    # Check if list is not empty
    if lst:
        # Return sum divided by length
        return sum(lst) / len(lst)
    # Return 0 for empty list
    else:
        return 0""",
    
    """# Calculate character frequency
# Input string
text = 'hello'

# Create frequency dictionary
freq = {c: text.count(c) for c in set(text)}""",
    
    """# File deletion example
# Import os module
import os

# Check if file exists
if os.path.exists('file.txt'):
    # Remove the file
    os.remove('file.txt')""",
    
    """# Function to split list into chunks
# Input: list and chunk size
# Output: generator of chunks
def chunks(lst, n):
    # Loop through list
    for i in range(0, len(lst), n):
        # Yield chunk
        yield lst[i:i+n]""",
    
    """# Calculate factorial iteratively
# Input number
n = 5

# Initialize factorial
fact = 1

# Loop from 1 to n
for i in range(1, n + 1):
    # Multiply current value
    fact *= i""",
    
    """# Remove None values from list
# List with None values
vals = [1, None, 3]

# Filter out None values
clean = [v for v in vals if v is not None]""",
    
    """# Split string by delimiter
# Input string
s = 'a,b,c'

# Split by comma
parts = s.split(',')""",
]

print(f"Human samples: {len(human_codes)}")
print(f"AI samples: {len(ai_codes)}")

# ============================================================================
# FEATURE EXTRACTION
# ============================================================================

human_features = [extract_enhanced_features(code) for code in human_codes]
ai_features = [extract_enhanced_features(code) for code in ai_codes]

X = np.array(human_features + ai_features)
y = np.array([0] * len(human_features) + [1] * len(ai_features))

print(f"\nDataset: {len(X)} samples, {X.shape[1]} features")

# ============================================================================
# PREPROCESSING
# ============================================================================

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Train: {len(X_train)}, Test: {len(X_test)}")

# ============================================================================
# MODEL TRAINING
# ============================================================================

models = {
    'Random Forest': RandomForestClassifier(
        n_estimators=200, 
        max_depth=15, 
        min_samples_split=5,
        random_state=42
    ),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=150, 
        learning_rate=0.1, 
        max_depth=5,
        random_state=42
    ),
    'Logistic Regression': LogisticRegression(
        random_state=42, 
        max_iter=2000, 
        C=0.5
    )
}

best_model = None
best_accuracy = 0
best_name = ""

print("\n" + "="*70)
print("MODEL COMPARISON")
print("="*70)

for name, model in models.items():
    print(f"\n--- {name} ---")
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Accuracy: {accuracy:.4f}")
    print(classification_report(y_test, y_pred, target_names=['Human', 'AI']))
    
    cv_scores = cross_val_score(model, X_scaled, y, cv=5)
    print(f"CV Mean: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
    
    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_model = model
        best_name = name

print("\n" + "="*70)
print(f"BEST: {best_name} - {best_accuracy:.4f}")
print("="*70)

# Confusion Matrix
y_pred_best = best_model.predict(X_test)
cm = confusion_matrix(y_test, y_pred_best)
print("\nConfusion Matrix:")
print(f"                Pred Human  Pred AI")
print(f"Actual Human    {cm[0][0]:10}  {cm[0][1]:7}")
print(f"Actual AI       {cm[1][0]:10}  {cm[1][1]:7}")

# Feature importance
if hasattr(best_model, 'feature_importances_'):
    features = ['Comment Ratio', 'Avg Line Length', 'Inline Comment', 
                'Has Docstring', 'Try Ratio', 'Func Ratio',
                'Avg Var Length', 'Blank Ratio', 'Print Density', 'Complexity']
    importances = best_model.feature_importances_
    print("\nFeature Importances:")
    for f, imp in sorted(zip(features, importances), key=lambda x: -x[1]):
        print(f"  {f:20s}: {imp:.4f}")

# ============================================================================
# SAVE MODEL
# ============================================================================

model_path = os.path.join(os.path.dirname(__file__), 'app', 'ai_classifier.joblib')
scaler_path = os.path.join(os.path.dirname(__file__), 'app', 'ai_scaler.joblib')

joblib.dump(best_model, model_path)
joblib.dump(scaler, scaler_path)

print(f"\n✓ Model saved: {model_path}")
print(f"✓ Scaler saved: {scaler_path}")
print("\n⚠ IMPORTANT: Update ai_detector.py to use extract_enhanced_features!")