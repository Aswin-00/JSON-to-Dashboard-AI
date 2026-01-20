# System Architecture: Local Data Injection Pattern

This document explains the core architecture of the Dashboard Gen application and why we use the **Local Data Injection** pattern.

## 🧠 The Core Concept

In most AI applications, users send their entire data to the AI to get an answer. In Dashboard Gen, we **never** send the full dataset to the LLM (AWS Bedrock). 

Instead, we use a two-step process:
1.  **AI (The Architect):** We send only the **Schema** (structure) and a **Small Sample** (3 rows) to the AI. The AI acts as an architect and writes the HTML/JavaScript code required to visualize that structure.
2.  **Server (The Builder):** Once the AI returns the "empty" dashboard code, our Python server injects the **Full Dataset** into the code before sending it to your browser.

## 🚀 Why we do this (Benefits)

### 1. Handling Large-Scale Data
LLMs have a "Context Window" limit (a maximum number of words they can read at once). If you have a 10MB JSON file, it would be too large for the AI to process. By only sending the schema, we can generate dashboards for datasets of virtually any size.

### 2. Significant Cost Savings
AI providers charge per "token" (roughly per word). 
- **Inefficient way:** Sending 10,000 rows of data = High cost.
- **Our way:** Sending 3 rows + Schema = Pennies.

### 3. Extreme Speed
Sending a massive JSON file over the internet to an AI API takes time. The LLM then takes even longer to "read" all those rows. By stripping the data, the API call returns in seconds rather than minutes.

### 4. Data Privacy & Security
This is the most important benefit for many users.
- Your actual sensitive data (financial figures, customer names, etc.) **never leaves your local environment.**
- The AI only sees the *shape* of your data, not the bulk of the content itself.

## 🛠️ How it is Implemented

The logic resides in `app.py`:

```python
# 1. We extract the schema and a tiny sample
builder.add_object(request.json_data)
schema = builder.to_schema()
sample = request.json_data[:3]

# 2. We ask the AI for code based ONLY on that schema
generated_html = model.call_model(schema, sample, instruction)

# 3. We "Paste" the full data into the code locally
injection_script = f"<script>window.RAW_DATA = {full_data};</script>"
final_html = generated_html.replace("<body>", "<body>" + injection_script)
```

By following this pattern, we combine the **intelligence of AI** with the **efficiency of local computing.**
