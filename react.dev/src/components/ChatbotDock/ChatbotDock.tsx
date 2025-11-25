/**
 * Floating iframe dock that embeds the standalone chatbot UI.
 */

import {useEffect, useId, useMemo, useState} from 'react';
import {useRouter} from 'next/router';
import styles from './ChatbotDock.module.css';

const normalizeOrigin = (value: string) => value.replace(/\/+$/, '');
const DEFAULT_ORIGIN = normalizeOrigin(
  process.env.NEXT_PUBLIC_CHATBOT_ORIGIN || 'http://localhost:5173'
);

const buildEmbedUrl = (origin: string) => `${origin}/?embed=react-docs`;

export function ChatbotDock() {
  const router = useRouter();
  const [isOpen, setIsOpen] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const [hasError, setHasError] = useState(false);
  const panelId = useId();
  const iframeSrc = useMemo(() => buildEmbedUrl(DEFAULT_ORIGIN), []);

  // Log khi component mount
  useEffect(() => {
    console.log('[ChatbotDock] Initialized with URL:', iframeSrc);
    console.log('[ChatbotDock] DEFAULT_ORIGIN:', DEFAULT_ORIGIN);
    
    // Test connection khi component mount
    fetch(iframeSrc, { method: 'HEAD', mode: 'no-cors' })
      .then(() => {
        console.log('[ChatbotDock] ✅ URL is accessible:', iframeSrc);
      })
      .catch((err) => {
        console.error('[ChatbotDock] ❌ URL fetch error:', err);
      });
  }, [iframeSrc]);

  useEffect(() => {
    // Thêm/remove class trên body để điều chỉnh layout
    if (isOpen) {
      document.body.classList.add('chatbot-open');
    } else {
      document.body.classList.remove('chatbot-open');
    }
    
    return () => {
      document.body.classList.remove('chatbot-open');
    };
  }, [isOpen]);

  // Lắng nghe navigation requests từ chatbot iframe
  useEffect(() => {
    const handleMessage = (event: MessageEvent) => {
      // Security: Verify origin
      const allowedOrigin = normalizeOrigin(DEFAULT_ORIGIN);
      if (event.origin !== allowedOrigin) {
        return;
      }

      // Handle navigation từ chatbot
      if (event.data?.type === 'NAVIGATE_TO') {
        const url = event.data.url;
        if (url) {
          console.log('[ChatbotDock] Client-side navigating to:', url);
          // Dùng Next.js router để navigate KHÔNG reload page
          // Chatbot iframe và state được preserve hoàn toàn
          router.push(url);
        }
      }
    };

    window.addEventListener('message', handleMessage);
    return () => window.removeEventListener('message', handleMessage);
  }, [router]);

  useEffect(() => {
    if (!isOpen) {
      return undefined;
    }
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setIsOpen(false);
      }
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [isOpen]);

  useEffect(() => {
    if (isOpen && !isLoaded) {
      console.log('[ChatbotDock] Opening chatbot, loading iframe from:', iframeSrc);
      // Reset error state when opening
      setHasError(false);
      // Set timeout to show error if iframe doesn't load within 10 seconds
      const timeout = setTimeout(() => {
        if (!isLoaded) {
          console.error('[ChatbotDock] ⏱️ Timeout: iframe did not load within 10 seconds');
          setHasError(true);
        }
      }, 10000);
      return () => clearTimeout(timeout);
    }
    return undefined;
  }, [isOpen, isLoaded, iframeSrc]);

  return (
    <div className={styles.container} data-open={isOpen}>
      <div className={styles.panel} data-open={isOpen} id={panelId} aria-hidden={!isOpen}>
        <iframe
          className={styles.frame}
          title="React documentation chatbot"
          src={iframeSrc}
          onLoad={() => {
            console.log('[ChatbotDock] ✅ iframe loaded successfully');
            setIsLoaded(true);
            setHasError(false);
          }}
          onError={(e) => {
            console.error('[ChatbotDock] ❌ iframe error:', e);
            setHasError(true);
            setIsLoaded(false);
          }}
        />
        {!isLoaded && !hasError && (
          <div className={styles.loadingOverlay}>
            <span>Starting chatbot…</span>
          </div>
        )}
        {hasError && (
          <div className={styles.errorOverlay}>
            <div className={styles.errorContent}>
              <p>Không thể kết nối với chatbot</p>
              <p className={styles.errorDetail}>
                Đảm bảo frontend-chatbot đang chạy trên {DEFAULT_ORIGIN}
              </p>
              <button
                type="button"
                className={styles.retryButton}
                onClick={() => {
                  setHasError(false);
                  setIsLoaded(false);
                  // Force iframe reload by changing key
                  window.location.reload();
                }}
              >
                Thử lại
              </button>
            </div>
          </div>
        )}
      </div>
      <button
        type="button"
        className={styles.toggleButton}
        aria-expanded={isOpen}
        aria-controls={panelId}
        onClick={() => {
          console.log('[ChatbotDock] Toggle button clicked, isOpen will be:', !isOpen);
          setIsOpen((prev) => !prev);
        }}
      >
        <span className={styles.toggleIcon} aria-hidden="true">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
            <path
              d="M12 3l2.7 5.5 6.1.9-4.4 4.2 1 6.2L12 17.6 6.6 19.8l1-6.2L3.2 9.4l6.1-.9L12 3z"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </span>
        <span className={styles.toggleLabel}>
          {isOpen ? 'Hide React chatbot' : 'Ask React docs'}
        </span>
      </button>
    </div>
  );
}

