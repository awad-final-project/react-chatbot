export const API_CONFIG = {
  baseURL: import.meta.env.VITE_BASE_URL || 'http://localhost:8000'
};

export const DOCS_CONFIG = {
  baseURL: import.meta.env.VITE_DOCS_BASE_URL || 'http://localhost:3001',
  section: 'learn'
};

export const MODELS = [
  { 
    id: 'rag', 
    name: 'RAG Model',
    description: 'Retrieval Augmented Generation — grounded answers from source docs'
  },
  { 
    id: 'gemini', 
    name: 'Gemini Model',
    description: 'Google Gemini AI — conversational reasoning and synthesis'
  },
  { 
    id: 'trained', 
    name: 'Trained Model',
    description: 'Fine-tuned GPT-2 — trained on curated React documentation'
  }
];