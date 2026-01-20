# JSON to Dashboard AI

A powerful AI-driven application that transforms raw JSON data into beautiful, interactive dashboards using AWS Bedrock.

## 🚀 Features

- **AI-Powered Visualization**: Uses AWS Bedrock to intelligently choose the best charts and layout for your data.
- **Interactive UI**: Paste your JSON, give instructions (e.g., "Use dark mode", "Add a sales heat map"), and watch the dashboard generate in real-time.
- **Clean Architecture**: Refactored with a provider-based pattern for easy extension to other AI models.
- **FastAPI Backend**: High-performance Python backend for handling data schema extraction and LLM calls.

## 📁 Project Structure

```text
.
├── app.py                 # FastAPI server entry point
├── providers/             # LLM logic (AWS Bedrock, etc.)
│   ├── base.py            # Base model class & utilities
│   ├── bedrock.py         # AWS Bedrock implementation
│   └── system_prompt.md   # AI generation rules
├── templates/             # Frontend assets
│   └── index.html         # Main dashboard builder interface
└── requirements.txt       # Project dependencies
```

## 🛠️ Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd JSON-to-Dashboard-AI
   ```

2. **Setup Virtual Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure AWS Credentials**:
   Ensure your AWS environment is configured with access to Bedrock. You can set your profile in `.env`:
   ```env
   aws-profile="your-profile-name"
   ```

## 🏃 Running the Application

Start the server using `uvicorn`:
```bash
python app.py
```
Open your browser and navigate to `http://localhost:8000`.

## 📖 Usage

1. Paste an array of JSON objects into the **Raw JSON Data** textarea.
2. Enter a prompt in the **User Prompt** field (e.g., "Create a summary dashboard with a focus on monthly growth").
3. Press **Enter** or click **Generate Dashboard**.
4. View the live interactive preview in the right pane.
