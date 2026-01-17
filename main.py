import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict
import re
import os
from dotenv import load_dotenv
from genson import SchemaBuilder

# Import the chat logic
from chat import call_bedrock


load_dotenv()

app = FastAPI()

# --- Configuration ---
# Enable CORS to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Type Definitions ---

class GenerateRequest(BaseModel):
    """
    Request model for the generate endpoint.
    Accepts arbitrary JSON data and a user instruction string.
    """
    json_data: Any
    instruction: str

# --- Helper Functions ---



def sanitize_json_for_js_injection(data: Any) -> str:
    """
    Serializes data to JSON and escapes </script> tags to prevent XSS when injecting into HTML.
    """
    json_str = json.dumps(data)
    # Prevent breaking out of the script tag
    return json_str.replace("</script>", "<\\/script>")

def strip_wrappers(text: str) -> str:
    """
    Clean up the LLM output by removing <reasoning> and <response> XML-style tags 
    that might be present in some model outputs.
    """
    # Remove all <reasoning>...</reasoning> and <response>...</response> blocks
    cleaned = re.sub(r'<reasoning>.*?</reasoning>', '', text, flags=re.DOTALL)
    cleaned = re.sub(r'<response>.*?</response>', '', cleaned, flags=re.DOTALL)
    return cleaned.strip()

# --- Routes ---

@app.post("/generate")
async def generate_dashboard(request: GenerateRequest):
    """
    Main endpoint to generate the dashboard.
    1. Extracts schema from input JSON.
    2. Calls LLM (Bedrock) to generate HTML code.
    3. Injects the raw data into the generated HTML.
    """
    # 1. Schema Extraction (for context)
    # 1. Schema Extraction (for context)
    builder = SchemaBuilder()
    builder.add_object(request.json_data)
    schema = builder.to_schema()

    # Create a small sample
    sample = None
    if isinstance(request.json_data, list):
        sample = request.json_data[:3]
    elif isinstance(request.json_data, dict):
        # If dict, simplistic sample; rely on schema mostly
        sample = request.json_data 

    # 2. LLM Code Generation
    try:
        # Call the chat logic to get the HTML dashboard code
        generated_html = call_bedrock(schema, sample, request.instruction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 3. Data Injection
    # We inject the data script at the beginning of the body or head to ensure it's available.
    data_json_safe = sanitize_json_for_js_injection(request.json_data)
    
    # Create the script tag that makes the data available globally
    injection_script = f"""
    <script>
        window.RAW_DATA = {data_json_safe};
        console.log("Data Loaded:", window.RAW_DATA.length, "rows");
    </script>
    """
    
    # Inject the script safely into the HTML
    if "<body" in generated_html:
        # Find the end of the opening body tag to inject right after it
        body_start_index = generated_html.find("<body")
        # Find closing bracket of body tag
        insert_index = generated_html.find(">", body_start_index) + 1
        final_html = generated_html[:insert_index] + injection_script + generated_html[insert_index:]
    else:
        # Fallback: Prepend to the whole thing if no body tag found
        final_html = injection_script + generated_html
    
    # 4. Final Cleanup
    final_html = strip_wrappers(final_html)

    return {"html": final_html}

@app.get("/")
async def read_root():
    """
    Serve the frontend HTML file.
    """
    with open("index.html", "r") as f:
        return HTMLResponse(content=f.read())

if __name__ == "__main__":
    import uvicorn
    # Allow running directly with python main.py
    uvicorn.run(app, host="0.0.0.0", port=8000)
