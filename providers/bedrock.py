import json
import boto3
import os
from typing import Dict, Any
from .base import ChatModelBase

class BedrockModel(ChatModelBase):
    """
    AWS Bedrock implementation for dashboard generation.

    This provider interacts with LLMs via the AWS Bedrock Runtime. It uses the
    master 'system_prompt.md' to guide the code generation process.

    Prerequisites:
        - Active AWS account with Bedrock access enabled for the requested model.
        - AWS credentials configured (profile name set via 'aws-profile' in .env).

    Methods:
        call_model(schema, sample, instruction): Sends the prompt to Bedrock and returns clean HTML.
    """

    def __init__(self, model_id: str = 'openai.gpt-oss-120b-1:0'):
        super().__init__(model_id)
        
    def call_model(self, schema: Dict[str, Any], sample: Any, instruction: str) -> str:
        """
        Calls AWS Bedrock to generate the complete HTML dashboard code.
        """
        profile = os.getenv("aws-profile", "default")
        session = boto3.Session(profile_name=profile, region_name="us-east-1")
        client = session.client("bedrock-runtime", region_name="us-east-1")

        user_message = (
            f"Data Schema: {json.dumps(schema)}\n"
            f"Data Sample: {json.dumps(sample)}\n"
            f"Instruction: {instruction}\n"
            "Assume window.RAW_DATA is already populated with the full dataset."
        )

        native_request = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            "max_completion_tokens": 4000,
            "temperature": 0.3,
            "top_p": 0.9,
            "stream": False
        }

        try:
            response = client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(native_request)
            )
            
            response_body = json.loads(response.get("body").read())
            content_text = response_body['choices'][0]['message']['content']
            
            # Clean up Markdown formatting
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
            raise Exception(f"AI Generation failed: {str(e)}")