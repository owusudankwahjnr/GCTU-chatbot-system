# GCTU Chatbot System

A comprehensive AI-powered support chatbot for Ghana Communication Technology University (GCTU), integrating with WhatsApp and Facebook. This system uses local Language Models and Vector Embeddings with Ollama to ensure privacy and low cost, alongside Google Gemini for high-quality language generation.

## Prerequisites & Requirements

To run this system locally or in production, you will need the following installed:

1. **Python 3.10+**: Ensure Python is installed on your machine.
2. **Ollama**: This project uses Ollama to run embedding models locally. 
   - Download and install Ollama from: [https://ollama.com/download](https://ollama.com/download)
   - Make sure Ollama is running in the background before starting the Django server.

## Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/owusudankwahjnr/GCTU-chatbot-system.git
   cd GCTU-chatbot-system
   ```

2. **Set up a Virtual Environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Ensure all dependencies from Django, LangChain, ChromaDB, etc., are installed)*

4. **Pull Local AI Models via Ollama:**
   The AI agent relies on the `nomic-embed-text` model for document embeddings.
   ```bash
   ollama run nomic-embed-text
   ```

5. **Set Up Environment Variables:**
   Create a `.env` file in the root directory (same level as `manage.py`) and populate it with your credentials. You can obtain the necessary API keys from the following links:
   - **Google Gemini API Key**: [Google AI Studio](https://aistudio.google.com/app/apikey)
   - **WhatsApp API (UltraMsg)**: [UltraMsg Dashboard](https://ultramsg.com/)
   - **Facebook Graph API**: [Meta for Developers](https://developers.facebook.com/apps)

   ```env
   # API Keys for generative models
   GOOGLE_GENAI_KEY=your_google_gemini_api_key

   # WhatsApp API configurations (UltraMsg or similar)
   WAAPI_BASE_URL=https://api.ultramsg.com/instance12345/
   WAAPI_TOKEN=your_waapi_token
   WAAPI_INSTANCE_ID=instance12345
   MY_WA_NUMBER=your_number@c.us

   # Facebook API configurations
   FACEBOOK_ACCESS_TOKEN=your_facebook_access_token
   FACEBOOK_APP_ID=your_app_id
   FACEBOOK_PAGE_ID=your_page_id
   FACEBOOK_APP_SECRET=your_app_secret
   FACEBOOK_VERIFY_TOKEN=your_verify_token
   ```

6. **Run Database Migrations:**
   ```bash
   python manage.py migrate
   ```

7. **Start the Django Development Server:**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
   **Important:** Before running this command, ensure Ollama is running locally, otherwise you will encounter a `ConnectionError: Failed to connect to Ollama`.

## Where to Personalize and Customize

If you are handing this project over or adjusting it to new requirements, here are the key places to make changes:

- **Knowledge Base (Information Source)**:
  - **File**: `docs/knowledge_base.json`
  - Update this JSON file to add, modify, or delete the university's FAQs, programs, and guidelines. The AI uses this data to answer questions.

- **AI Agent Prompts and Models**:
  - **File**: `waapi_project/utils/aiAgent.py`
  - **Prompt**: Modify `custom_prompt` template to change the chatbot's persona, tone, or specific instructions on how to respond.
  - **LLM/Embeddings**: If you want to switch to a different model (e.g., local LLMs via Ollama instead of Gemini), you can update the `GoogleGenerativeAI` and `OllamaEmbeddings` sections here.

- **WhatsApp & Facebook Integration Logic**:
  - **WhatsApp**: Look inside `whatsapp/views.py` and `whatsapp/urls.py` to see how messages are received and replied to.
  - **Facebook**: Check the `facebook/` app directory to customize Facebook Messenger behavior.

- **Customer Support & Database**:
  - **File**: `customer_support/models.py`
  - The database models can be expanded here. In `aiAgent.py`, there is commented-out code to load knowledge base entries directly from the database instead of the JSON file. You can switch to this method if you want to manage data via Django's Admin Panel.

## Troubleshooting

- **ConnectionError: Failed to connect to Ollama**:
  Ensure the Ollama application is open on your computer. You can test it by running `ollama list` in your terminal to see available models.
