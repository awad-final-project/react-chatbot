import {useEffect, useState} from 'react';
import ChatInterface from './components/ChatInterface';
import Header from './components/Header';
import './App.css';

function App() {
  const [isEmbedded, setIsEmbedded] = useState(false);

  useEffect(() => {
    console.log('[Frontend-Chatbot] App mounted');
    console.log('[Frontend-Chatbot] Current URL:', window.location.href);
    console.log('[Frontend-Chatbot] Search params:', window.location.search);
    
    const params = new URLSearchParams(window.location.search);
    const embedParam = params.get('embed');
    const embedded = embedParam === 'react-docs';
    
    console.log('[Frontend-Chatbot] Embed param:', embedParam);
    console.log('[Frontend-Chatbot] Is embedded:', embedded);
    
    setIsEmbedded(embedded);
  }, []);

  return (
    <div className={`app-frame ${isEmbedded ? 'app-embedded' : ''}`}>
      {!isEmbedded && (
        <aside className="app-sidebar" aria-label="Secondary navigation">
          <div className="sidebar-top">
            <button type="button" className="sidebar-logo" aria-label="React Docs Gemini">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 3l3 6 6 .9-4.5 4.4 1 6-5.5-3-5.5 3 1-6L3 9.9 9 9z" />
              </svg>
            </button>
            <button type="button" className="sidebar-action" aria-label="Start a new chat">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 5v14" />
                <path d="M5 12h14" />
              </svg>
            </button>
            <button type="button" className="sidebar-action" aria-label="Open conversation list">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="4" y="4" width="16" height="16" rx="2" />
                <line x1="8" y1="9" x2="16" y2="9" />
                <line x1="8" y1="15" x2="13" y2="15" />
              </svg>
            </button>
          </div>
          <div className="sidebar-bottom">
            <button type="button" className="sidebar-action" aria-label="Open settings">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="3" />
                <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06A1.65 1.65 0 0 0 15 19.4a1.65 1.65 0 0 0-1 .6 1.65 1.65 0 0 0-.37 1.05V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-.37-1.05 1.65 1.65 0 0 0-1-.6 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.6 15a1.65 1.65 0 0 0-.6-1 1.65 1.65 0 0 0-1.05-.37H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.05-.37 1.65 1.65 0 0 0 .6-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.6a1.65 1.65 0 0 0 1-.6 1.65 1.65 0 0 0 .37-1.05V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 .37 1.05 1.65 1.65 0 0 0 1 .6 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1 .6 1.65 1.65 0 0 0 1.05.37H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.05.37 1.65 1.65 0 0 0-.46.66z" />
              </svg>
            </button>
          </div>
        </aside>
      )}
      <div className="app-main">
        {!isEmbedded && <Header />}
        <ChatInterface />
      </div>
    </div>
  );
}

export default App;
