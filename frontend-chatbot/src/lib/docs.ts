import { DOCS_CONFIG } from '../config';

const FILE_ROUTE_OVERRIDES: Record<string, string> = {
  index: '/',
};

const ensureLeadingSlash = (value: string) => (value.startsWith('/') ? value : `/${value}`);

const stripExtension = (filename?: string) => {
  if (!filename) {
    return null;
  }
  return filename.replace(/\.md$/i, '');
};

export const getDocsUrlForFilename = (filename?: string) => {
  const slug = stripExtension(filename);
  if (!slug) {
    return null;
  }

  const overridePath = FILE_ROUTE_OVERRIDES[slug];
  if (overridePath) {
    return `${DOCS_CONFIG.baseURL}${ensureLeadingSlash(overridePath)}`;
  }

  const section = DOCS_CONFIG.section ? `/${DOCS_CONFIG.section}` : '';
  return `${DOCS_CONFIG.baseURL}${section}/${slug}`;
};

