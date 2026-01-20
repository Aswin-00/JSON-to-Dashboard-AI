# providers package

This package handles the communication with various AI models to generate dashboard code.

## Structure

- `base.py`: Contains the `ChatModelBase` abstract class which defines the interface for all model providers. It also includes shared utility methods for JSON sanitization and response cleaning.
- `bedrock.py`: Implementation of `ChatModelBase` for AWS Bedrock, specifically configured for the OpenAI-compatible API format.
- `system_prompt.md`: The detailed system instructions provided to the LLM to guide dashboard generation.
- `__init__.py`: Package entry point providing a convenience `call_bedrock` function.

## Adding a New Provider

To add a new AI provider:
1. Create a new file (e.g., `openai_provider.py`).
2. Inherit from `ChatModelBase`.
3. Implement the `call_model` method.
4. (Optional) Register it in `__init__.py`.
