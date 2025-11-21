# React Docs Q&A Chatbot - Frontend

A simple chat interface to interact with AI models trained on React documentation. Ask questions about React and get intelligent responses from RAG, Gemini, or fine-tuned GPT-2 models.

## Key Features
- ✅ Simple chat interface - no authentication required
- ✅ Support for 3 AI models: RAG, Gemini, and Trained (GPT-2)
- ✅ Real-time message exchange with backend
- ✅ Model selection dropdown
- ✅ Clean and responsive UI

## Tech Stack
| Category | Tools / Frameworks      |
| -------- | ----------------------- |
| Frontend | React, Vite, TypeScript |
| Backend  | Python, FastAPI         |
| AI Models | RAG, Gemini, GPT-2     |

## Project Structure
```bash
frontend-chatbot/
├── src/
│   ├── components/
│   │   ├── ChatInterface.tsx    # Main chat component
│   │   └── Header.tsx            # Simple header
│   ├── App.tsx                   # Root component
│   ├── App.css                   # Main styles
│   ├── config.ts                 # API config and models list
│   └── main.tsx                  # Entry point
├── .env                          # Environment variables
├── package.json
└── vite.config.ts
```

## Installation

```bash
npm install
```

## Configuration

Create or update `.env` file:

```env
VITE_BASE_URL=http://localhost:8000
```

## Development

```bash
npm run dev
```

Open browser at: http://localhost:5173

## Build for Production

```bash
npm run build
npm run preview
```

## API Integration

The frontend sends POST requests to:

```
POST /api/chat
Content-Type: application/json

{
  "text": "Your question here",
  "model": "rag" | "gemini" | "trained"
}
```

Expected response:

```json
{
  "response": "AI answer",
  "answer": "Or answer field"
}
```

## Available Models

1. **RAG Model** - Retrieval Augmented Generation (document search + generation)
2. **Gemini Model** - Google Gemini AI (intelligent responses)
3. **Trained Model** - GPT-2 Fine-tuned on React docs

## Changes from Previous Version

- ❌ Removed authentication (Google OAuth, Login)
- ❌ Removed database and conversation sessions
- ❌ Removed sidebar and chat history
- ❌ Removed image upload functionality
- ✅ Simple chat interface only
- ✅ Model selector
- ✅ Clean, minimal UI

