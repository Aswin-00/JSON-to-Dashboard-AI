import os
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from genson import SchemaBuilder
from providers.bedrock import BedrockModel
import uvicorn
   

# --- Configuration ---
load_dotenv()
model = BedrockModel()
builder = SchemaBuilder()
app = FastAPI(title="JSON to Dashboard AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    """
    Request model for the generate endpoint.
    Accepts arbitrary JSON data and a user instruction string.
    """
    json_data: Any
    instruction: str

@app.post("/generate")
async def generate_dashboard(request: GenerateRequest):
    """
    Main endpoint to generate the dashboard.
    1. Extracts schema from input JSON.
    2. Calls LLM (Bedrock) to generate HTML code.
    3. Injects the raw data into the generated HTML.
    """
    # 1. Schema Extraction (for context)
    builder.add_object(request.json_data)
    schema = builder.to_schema()

    # Create a small sample
    sample = None
    if isinstance(request.json_data, list):
        sample = request.json_data[:3]
    elif isinstance(request.json_data, dict):
        sample = request.json_data 
    try:
        generated_html = model.call_model(schema, sample, request.instruction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    data_json_safe = model.sanitize_json_for_js_injection(request.json_data)    
    # Create the script tag that makes the data available globally
    with open("./data.json", "w") as f:
        f.write(data_json_safe)
        f.close()

    injection_script = f"""
    <script>
        window.RAW_DATA = {data_json_safe};
        console.log("Data Loaded:", window.RAW_DATA.length, "rows");
    </script>
    """
    
    # Inject the script safely into the HTML
    if "<body" in generated_html:
        body_start_index = generated_html.find("<body")
        insert_index = generated_html.find(">", body_start_index) + 1
        final_html = generated_html[:insert_index] + injection_script + generated_html[insert_index:]
    else:
        final_html = injection_script + generated_html
    
    # 4. Final Cleanup
    final_html = model.strip_wrappers(final_html)

    return {"html": final_html}

@app.get("/")
async def main():
    """
    Serve the frontend HTML file.
    """
    template_path = os.path.join("templates", "index.html")      
    with open(template_path, "r") as f:
        return HTMLResponse(content=f.read())

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
