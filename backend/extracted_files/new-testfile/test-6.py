# Create a list of numbers
numbers = [1, 2, 3, 4, 5]

# Initialize empty list to store squared values
squared = []

# Loop through each number in the list
for x in numbers:
    # Check if number is greater than 2
    if x > 2:
        # Calculate square of the number
        square = x ** 2
        # Append squared value to the list
        squared.append(square)

# Print the result
print(squared)