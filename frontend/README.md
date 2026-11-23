# AgriBuddy Frontend

A beautiful, modern Streamlit interface for querying agricultural knowledge using AI.

## Features

- 🌱 **Modern UI**: Clean, gradient-based design with smooth animations
- 💬 **Real-time Streaming**: See responses as they're generated
- 📝 **Chat History**: Maintain conversation context across queries
- ⚙️ **Configurable**: Easy backend URL configuration
- 📱 **Responsive**: Works on desktop and mobile devices

## Installation

The frontend dependencies are already included in the main `requirements.txt`. Install them:

```bash
pip install -r requirements.txt
```

## Configuration

Set the backend URL in your `.env` file:

```env
BACKEND_URL=http://localhost:8000
```

If not set, it defaults to `http://localhost:8000`.

## Running the Frontend

Make sure the backend API is running first:

```bash
# Start the backend (from project root)
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

Then, in a new terminal, start the Streamlit frontend:

```bash
streamlit run frontend/app.py
```

The frontend will open in your browser at `http://localhost:8501`.

## Usage

1. Open the Streamlit app in your browser
2. Type your agricultural question in the input box
3. Click "Send 🚀" or press Enter
4. Watch AgriBuddy generate a real-time response
5. Continue the conversation with follow-up questions

## Example Questions

- "What is natural farming?"
- "How do I prepare Jeevamrut?"
- "What are the benefits of organic farming?"
- "Explain soil health management"
- "How to control pests naturally?"

## Customization

You can customize the appearance by modifying the CSS in `frontend/app.py`. The styling includes:

- Gradient backgrounds
- Custom chat message bubbles
- Styled buttons and inputs
- Responsive layout

## Troubleshooting

**Connection Error**: Ensure the backend is running and the `BACKEND_URL` is correct.

**Slow Response**: Check that Ollama is running and the model is loaded.

**Empty Responses**: Verify that documents have been ingested into Weaviate.
