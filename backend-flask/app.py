from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests
import uuid
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

WATSONX_API_KEY = os.getenv("WATSONX_API_KEY")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID").strip()

print("✅ API KEY:", WATSONX_API_KEY[:4] + "****")
print("✅ PROJECT ID:", WATSONX_PROJECT_ID)

# UUID validation
try:
    uuid.UUID(WATSONX_PROJECT_ID, version=4)
    print("✅ Valid UUID v4")
except ValueError:
    print("❌ Invalid UUID for project ID — check your .env")
    exit(1)

IBM_IAM_URL = "https://iam.cloud.ibm.com"
IBM_API_URL = "https://us-south.ml.cloud.ibm.com"
VERSION = "2023-05-29"

def get_token():
    res = requests.post(
        f"{IBM_IAM_URL}/identity/token",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": WATSONX_API_KEY
        }
    )
    print("🔁 Token status:", res.status_code)
    res.raise_for_status()
    return res.json()["access_token"]

@app.route('/api/chat', methods=['POST'])
def chat():
    prompt = request.json.get("prompt")

    try:
        token = get_token()

        url = f"{IBM_API_URL}/ml/v1/text/chat?version={VERSION}"

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        data = {
            "model_id": "ibm/granite-3-2b-instruct",
            "project_id": WATSONX_PROJECT_ID,
            "messages": [
                {
                    "role": "system",
                    "content": "You are Granite, an AI tutor. You explain clearly and encourage learning."
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
            "frequency_penalty": 0,
            "presence_penalty": 0,
            "temperature": 0,
            "top_p": 1,
            "max_tokens": 2000,
            "seed": None,
            "stop": []
        }

        res = requests.post(url, headers=headers, json=data)
        print("🧠 Granite chat response:", res.status_code, res.text)
        res.raise_for_status()

        message = res.json()["choices"][0]["message"]["content"]
        return jsonify({"response": message})

    except Exception as e:
        print("❌ Error:", str(e))
        return jsonify({"error": str(e)}), 500
    

if __name__ == '__main__':
    app.run(debug=True, port=5000)
