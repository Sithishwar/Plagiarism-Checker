# Import necessary modules for error handling
try:
    # Open the file in read mode
    with open('file.txt', 'r') as f:
        # Read all content from the file
        data = f.read()
    
    # Convert data to uppercase
    uppercase_data = data.upper()
    
    # Print the converted data
    print(uppercase_data)

# Catch any exception that occurs
except Exception as e:
    # Print error message
    print('An error occurred while reading the file')