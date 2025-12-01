# Function to perform basic arithmetic operations
# Parameters:
#   a: first number
#   b: second number  
#   op: operation to perform (+, -, *, /)
# Returns: result of the operation
def calculate(a, b, op):
    # Check if operation is addition
    if op == '+':
        # Return sum of a and b
        return a + b
    # Check if operation is subtraction
    elif op == '-':
        # Return difference
        return a - b
    # Check if operation is multiplication
    elif op == '*':
        # Return product
        return a * b
    # Otherwise, perform division
    else:
        # Check if b is not zero to avoid division error
        if b != 0:
            # Return division result
            return a / b
        # If b is zero, return 0
        else:
            return 0

# Test the function
print(calculate(10, 5, '+'))