import json
import boto3
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()
def call_bedrock(schema: Dict[str, Any], sample: Any, instruction: str) -> str:
    """
    Calls AWS Bedrock to generate the complete HTML dashboard code.
    """
    profile=os.getenv("aws-profile")
    session = boto3.Session(profile_name=profile,region_name="us-east-1")
    client = session.client("bedrock-runtime", region_name="us-east-1")
    # Prompt Engineering for Code Generation
    # Prompt Engineering for Code Generation
    system_prompt = (
        "You are an expert Frontend Developer and Data Visualization Specialist. "
        "Your task is to write a single-file, self-contained HTML dashboard using Tailwind CSS and Chart.js. "
        "The data is provided in a global JavaScript variable named `window.RAW_DATA`. "
        "You MUST:\n"
        "1. Generate ONLY the raw HTML code. Do NOT include explanations, comments, or markdown formatting like ```html. "
        "2. The output must start with <!DOCTYPE html> and end with </html>. "
        "3. Create a clean business dashboard. Show a total spending summary at the top, a Chart.js visualization in the middle, and a simple data table below. "
        "4. Use a professional font (Inter/Roboto) and a light grey background with glassmorphic white cards. "
        "5. Analyze the schema to choose the best visualization type (Bar, Line, Pie) automatically. "
        "6. Write robust JavaScript to process `window.RAW_DATA`. Handle cases where keys might be missing or data structure varies slightly. "
        "7. Ensure the code is self-contained (use CDNs for Tailwind and Chart.js). "
        "8. Return ONLY the HTML string."
    )
    
    user_message = (
        f"Data Schema: {json.dumps(schema)}\n"
        f"Data Sample: {json.dumps(sample)}\n"
        f"Instruction: {instruction}\n"
        "Assume window.RAW_DATA is already populated with the full dataset."
    )

    # API Request Body (OpenAI-compatible format)
    model_id = 'openai.gpt-oss-120b-1:0'
    
    native_request = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "max_completion_tokens": 4000,
        "temperature": 0.3,
        "top_p": 0.9,
        "stream": False
    }

    try:
        response = client.invoke_model(
            modelId=model_id,
            body=json.dumps(native_request)
        )
        
        response_body = json.loads(response.get("body").read())
        content_text = response_body['choices'][0]['message']['content']
        
        # Strip Markdown if present
        cleaned_html = content_text.strip()
        if cleaned_html.startswith("```html"):
            cleaned_html = cleaned_html[7:]
        elif cleaned_html.startswith("```"):
            cleaned_html = cleaned_html[3:]
        if cleaned_html.endswith("```"):
            cleaned_html = cleaned_html[:-3]
            
        return cleaned_html.strip()


    except Exception as e:
        print(f"Error calling Bedrock: {e}")
        raise HTTPException(status_code=500, detail=f"AI Generation failed: {str(e)}")
