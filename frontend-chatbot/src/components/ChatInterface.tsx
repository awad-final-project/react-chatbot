import { useState, useRef, useEffect, type FormEvent, type KeyboardEvent } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { API_CONFIG, MODELS } from '../config';
import { getDocsUrlForFilename } from '../lib/docs';

interface Reference {
  title?: string;
  filename?: string;
  start_line?: number;
  end_line?: number;
  snippet?: string;
  rank?: number;
  score?: number;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  references?: Reference[];
}

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState(MODELS[0].id);
  const [showModelMenu, setShowModelMenu] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const modelMenuRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const suggestions = [
    'Summarize the core React hooks',
    'Compare state and props with a simple example',
    'Show how to use Context API in a project'
  ];

  const formatTime = (value: Date) =>
    new Intl.DateTimeFormat('en-US', { hour: '2-digit', minute: '2-digit' }).format(value);

  // Auto scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Close model menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (modelMenuRef.current && !modelMenuRef.current.contains(event.target as Node)) {
        setShowModelMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    if (!textareaRef.current) {
      return;
    }
    const element = textareaRef.current;
    element.style.height = 'auto';
    element.style.height = `${Math.min(element.scrollHeight, 220)}px`;
  }, [input]);

  const handleSuggestionClick = (prompt: string) => {
    setInput(prompt);
    requestAnimationFrame(() => {
      textareaRef.current?.focus();
    });
  };

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement> | KeyboardEvent<HTMLTextAreaElement>
  ) => {
    event.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch(`${API_CONFIG.baseURL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: input,
          model: selectedModel
        }),
      });

      const data = await response.json();
      
      if (data.response || data.answer) {
        const assistantMessage: Message = {
          role: 'assistant',
          content: data.response || data.answer,
          timestamp: new Date(),
          references: data.references
        };
        setMessages(prev => [...prev, assistantMessage]);
      } else if (data.error) {
        const errorMessage: Message = {
          role: 'assistant',
          content: `Error: ${data.error}`,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, errorMessage]);
      }
    } catch (error) {
      console.error('Error:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, something went wrong while processing your request.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-surface">
      <div className="conversation-wrapper">
        {messages.length === 0 ? (
          <section className="conversation-empty">
            <div className="empty-badge">Show reasoning steps</div>
            <h2>Hi, I'm Gemini</h2>
            <p>Ask anything about the React docs, component architecture, hooks, and more.</p>
            <div className="empty-actions">
              {suggestions.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  className="empty-action"
                  onClick={() => handleSuggestionClick(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </section>
        ) : (
          <div className="conversation-stream">
            {messages.map((msg, idx) => (
              <article key={idx} className={`message-card ${msg.role}`}>
                <div className="message-avatar" aria-hidden="true">
                  {msg.role === 'assistant' ? (
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 4l2.1 3.9 4.4.6-3.2 3.1.8 4.3L12 13.8l-4.1 2.1.8-4.3-3.2-3.1 4.4-.6z" />
                    </svg>
                  ) : (
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                      <circle cx="12" cy="8" r="4" />
                      <path d="M5 20a7 7 0 0 1 14 0" />
                    </svg>
                  )}
                </div>
                <div className="message-body">
                  <header className="message-header">
                    <span className="message-author">{msg.role === 'assistant' ? 'Chatbot' : 'You'}</span>
                    <time className="message-time" dateTime={msg.timestamp.toISOString()}>
                      {formatTime(msg.timestamp)}
                    </time>
                  </header>
                  <div className="message-text">
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                      components={{
                        a: ({ node, ...props }) => (
                          <a {...props} target="_blank" rel="noreferrer" />
                        ),
                        table: ({ node, ...props }) => (
                          <div style={{ overflowX: 'auto' }}>
                            <table {...props} />
                          </div>
                        )
                      }}
                    >
                      {msg.content}
                    </ReactMarkdown>
                  </div>
                  {msg.role === 'assistant' && msg.references?.length ? (
                    <div className="message-references">
                      <div className="message-references-title">References</div>
                      {msg.references.map((ref, refIdx) => {
                        const referenceHref = getDocsUrlForFilename(ref.filename);
                        const title = ref.title || ref.filename || `Reference ${refIdx + 1}`;
                        const hasLines = typeof ref.start_line === 'number' && typeof ref.end_line === 'number';
                        if (referenceHref) {
                          return (
                            <a
                              className="reference-item reference-item-link"
                              key={`${ref.filename}-${refIdx}`}
                              href={referenceHref}
                              target="_blank"
                              rel="noopener noreferrer"
                              title={`Open ${title} in React docs`}
                            >
                              <div className="reference-title">{title}</div>
                              {(ref.filename || hasLines) && (
                                <div className="reference-meta">
                                  {ref.filename || 'React docs'}
                                  {hasLines ? ` · Lines ${ref.start_line}–${ref.end_line}` : ''}
                                </div>
                              )}
                              {ref.snippet ? (
                                <div className="reference-snippet">{ref.snippet}</div>
                              ) : null}
                            </a>
                          );
                        }
                        return (
                          <div className="reference-item" key={`${ref.filename}-${refIdx}`}>
                            <div className="reference-title">{title}</div>
                            {(ref.filename || hasLines) && (
                              <div className="reference-meta">
                                {ref.filename || 'React docs'}
                                {hasLines ? ` · Lines ${ref.start_line}–${ref.end_line}` : ''}
                              </div>
                            )}
                            {ref.snippet ? (
                              <div className="reference-snippet">{ref.snippet}</div>
                            ) : null}
                          </div>
                        );
                      })}
                    </div>
                  ) : null}
                </div>
              </article>
            ))}
            {loading && (
              <article className="message-card assistant loading">
                <div className="message-avatar" aria-hidden="true">
                  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M12 4l2.1 3.9 4.4.6-3.2 3.1.8 4.3L12 13.8l-4.1 2.1.8-4.3-3.2-3.1 4.4-.6z" />
                  </svg>
                </div>
                <div className="message-body">
                  <header className="message-header">
                    <span className="message-author">Gemini</span>
                    <span className="message-time">Drafting...</span>
                  </header>
                  <div className="thinking-dots" aria-live="polite">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </article>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      <div className="composer-container">
        <form onSubmit={handleSubmit} className="composer-form">
          <div className="composer-bar">
            <div className="model-picker" ref={modelMenuRef}>
              <button
                type="button"
                className={`model-picker-button ${showModelMenu ? 'open' : ''}`}
                onClick={() => setShowModelMenu(!showModelMenu)}
                disabled={loading}
                aria-haspopup="listbox"
                aria-expanded={showModelMenu}
              >
                <span className="model-picker-text">
                  <span className="model-picker-label">Model</span>
                  <span className="model-picker-name" aria-live="polite">
                    {MODELS.find(m => m.id === selectedModel)?.name || 'Model'}
                  </span>
                </span>
                <svg
                  className="model-picker-caret"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <polyline points="6 9 12 15 18 9"></polyline>
                </svg>
              </button>

              {showModelMenu && (
                <div className="model-selector-menu" role="listbox">
                  <div className="model-menu-header">Select a model</div>
                  {MODELS.map((model) => (
                    <button
                      type="button"
                      key={model.id}
                      className={`model-menu-item ${selectedModel === model.id ? 'selected' : ''}`}
                      onClick={() => {
                        setSelectedModel(model.id);
                        setShowModelMenu(false);
                      }}
                      role="option"
                      aria-selected={selectedModel === model.id}
                    >
                      <div className="model-info">
                        <div className="model-name">{model.name}</div>
                        <div className="model-description">{model.description}</div>
                      </div>
                      {selectedModel === model.id && (
                        <div className="model-check">
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                            <polyline points="20 6 9 17 4 12"></polyline>
                          </svg>
                        </div>
                      )}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="composer-input">
              <textarea
                ref={textareaRef}
                className="composer-textarea"
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Ask about React hooks, component, performance..."
                rows={1}
                disabled={loading}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    handleSubmit(event);
                  }
                }}
              />
              <button
                type="submit"
                disabled={!input.trim() || loading}
                className="composer-send"
                aria-label="Send message"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M22 2L11 13" />
                  <path d="M22 2l-7 20-4-9-9-4 20-7z" />
                </svg>
              </button>
            </div>
          </div>

          <div className="composer-hints">
            {/* <span>Gemini can summarize, explain, and surface examples from the React documentation.</span> */}
          </div>
        </form>
      </div>
    </div>
  );
}
