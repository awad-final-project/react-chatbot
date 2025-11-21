export default function Header() {
  return (
    <header className="app-header">
      <div className="brand-block">
        <div className="brand-avatar" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 4l2.1 3.9 4.4.6-3.2 3.1.8 4.3L12 13.8l-4.1 2.1.8-4.3-3.2-3.1 4.4-.6z" />
          </svg>
        </div>
        <div className="brand-text">
          <span className="brand-title">Chatbot</span>
          <span className="brand-subtitle">React Docs Q&A</span>
        </div>
      </div>
      <div className="header-actions">
        <span className="header-badge">PRO</span>
        <button type="button" className="header-icon-button" aria-label="Chia sẻ">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7" />
            <polyline points="16 6 12 2 8 6" />
            <line x1="12" y1="2" x2="12" y2="15" />
          </svg>
        </button>
        <button type="button" className="header-icon-button" aria-label="Tài khoản">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="7" r="4" />
            <path d="M5.5 21a6.5 6.5 0 0 1 13 0" />
          </svg>
        </button>
      </div>
    </header>
  );
}
