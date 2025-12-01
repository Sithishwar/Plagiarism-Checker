# Import json module for JSON operations
import json

# Function to fetch data from API
# Parameter: url (string) - API endpoint
# Returns: JSON string with response data
def fetch_data(url):
    # Create mock response data
    # Dictionary with status and items
    data = {
        'status': 'ok',
        'items': [1, 2, 3]
    }
    
    # Convert dictionary to JSON string
    json_string = json.dumps(data)
    
    # Return the JSON string
    return json_string

# Call the function with API URL
response = fetch_data('api.com')

# Parse JSON string to dictionary
result = json.loads(response)

# Print the status field
print(result['status'])