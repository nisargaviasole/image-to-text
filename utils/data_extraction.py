from groq import Groq
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.get_env("GROQ_API_KEY"))

def extract_license_info(text: str):
    prompt = f"""
        You are an information extraction model. 
        Extract ONLY the following fields from the OCR text:

        - License number
        - Status
        - State
        - Date Issued
        - Date Expire
        - Class Code
        - License Class

        Return clean JSON with these exact keys.
        Use null for missing fields.
        DO NOT add any explanation.

        TEXT:
        {text}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw = response.choices[0].message.content
    print(raw)
    # Convert to python dict
    try:
        return json.loads(raw)
    except:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        return json.loads(raw[start:end])
