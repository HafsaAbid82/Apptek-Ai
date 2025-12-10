import requests
import os
from io import BytesIO
import librosa
import soundfile as sf 

# --- Configuration ---
url = "https://api.apptek.com/api/v2/language_id"
APPTEK_API_KEY = "d91a0bd2-7166-4261-9cd4-adbe4808475a" 
FILE_PATH = "Sample.mp3" 
CONTENT_TYPE = "audio/wav" 
request_id = None # Initialize outside to ensure global scope

# --- Step 1: Audio Loading and Conversion ---
try:
    speech, sr = librosa.load(FILE_PATH, sr=16000)
    audio_buffer = BytesIO()
    sf.write(audio_buffer, speech, sr, format='wav')
    audio_buffer.seek(0)
    
except FileNotFoundError:
    print(f"\nERROR: File not found at path: {FILE_PATH}.")
    exit()
except Exception as e:
    print(f"\nAn error occurred during audio loading/conversion: {e}")
    exit()

# --- Step 2: Submission (POST) ---
try:
    files = {
        'file': (os.path.basename(FILE_PATH), audio_buffer, CONTENT_TYPE),
    }
    headers = {
        "accept": "application/json",
        "Content-Type": CONTENT_TYPE,
        "x-token": APPTEK_API_KEY,
    } 

    print(f"Submitting {FILE_PATH} to the LID service...")
    response = requests.post(
        url, 
        headers=headers, 
        files=files 
    )

    if response.status_code == 200:
        response_json = response.json()
        print("\n--- Successful Submission Response ---")
        print(response_json)
        
        # CORRECTED: Access JSON and store the request_id in the global variable
        request_id = response_json.get("request_id") 
    else:
        print(f"\n--- API Submission Error ({response.status_code}) ---")
        print(response.text) 
        exit() # Stop if submission failed to prevent checking a bad ID
        
except Exception as e:
    print(f"\nAn unexpected error occurred during the API call: {e}")
    exit()

# --- Step 3: Status Check (GET) ---

# Check if we successfully got a request ID before proceeding
if request_id:
    # CORRECTED: Use an f-string to properly format the URL
    url2 = f"https://api.apptek.com/api/v2/language_id/{request_id}" 
    
    # Headers for status check
    headers2 = {
        "accept": "application/json", # Use JSON for better status handling
        "x-token": APPTEK_API_KEY,    # Use the correct API key
    }
    
    print(f"\nChecking status for Request ID: {request_id}...")
    response2 = requests.get(url2, headers=headers2)
    
    print(f"\n--- API Status Response ({response2.status_code}) ---")
    
    # The response will be 204 (Processing) or 200 (Completed/Failed)
    if response2.status_code == 200:
        # If 200, the body should contain the status or final results
        print(response2.json())
    else:
        # If 204 or an error, print the status code
        print(response2.text)
else:
    print("\n⚠️ Status check skipped because no Request ID was received.")

