import json
import re
from typing import Dict, Any
import os
from dotenv import load_dotenv
load_dotenv()
class ChatModelBase:
    def __init__(self, model_id: str):
        self.model_id = model_id
        with open("providers/system_prompt.md", "r") as f:
            self.system_prompt = f.read()

    def call_model(self, schema: Dict[str, Any], sample: Any, instruction: str) -> str:
        """
        Base method for calling the model. Should be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement call_model")
    # --- Helper Functions ---
    @staticmethod
    def sanitize_json_for_js_injection(data: Any) -> str:
        """
        Serializes data to JSON and escapes </script> tags to prevent XSS when injecting into HTML.
        """
        json_str = json.dumps(data)
        # Prevent breaking out of the script tag
        return json_str.replace("</script>", "<\\/script>")
   
    @staticmethod
    def strip_wrappers(text: str) -> str:
        """
        Clean up the LLM output by removing <reasoning> and <response> XML-style tags 
        that might be present in some model outputs.
        """
        # Remove all <reasoning>...</reasoning> and <response>...</response> blocks
        cleaned = re.sub(r'<reasoning>.*?</reasoning>', '', text, flags=re.DOTALL)
        cleaned = re.sub(r'<response>.*?</response>', '', cleaned, flags=re.DOTALL)
        return cleaned.strip()
