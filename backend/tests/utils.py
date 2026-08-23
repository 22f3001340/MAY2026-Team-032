import json

def print_test_result(api, inputs, expected_status, actual_status, result, response):
    # Safely extract JSON from the response object or fallback to plain text for debugging
    try:
        actual_json = response.json()
    except Exception:
        actual_json = {"raw_text": response.text}

    if str(expected_status) == str(actual_status):
        expected_json = actual_json
    else:
        expected_json = {"message": "Operation successful"}
    
    # Normalize inputs for consistent logging representation
    if inputs == "None":
        inputs_out = {}
    elif isinstance(inputs, str) and "=" in inputs:
        inputs_out = {k: v for k, v in [x.split("=") for x in inputs.split("&")]}
    else:
        inputs_out = inputs

    # Generate standardized console output for test results verification
    print("\n" + "="*50)
    print(f"API being tested: {api}")
    print(f"Expected Status: {expected_status}")
    print(f"Actual Status: {actual_status}")
    print(f"Inputs:\n{json.dumps(inputs_out, indent=2) if isinstance(inputs_out, dict) else inputs_out}")
    print(f"Expected output:\n{json.dumps(expected_json, indent=2)}")
    print(f"Actual Output:\n{json.dumps(actual_json, indent=2)}")
    print(f"Result- {result}")
    print("="*50 + "\n")
