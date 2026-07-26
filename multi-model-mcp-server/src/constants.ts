export const OPENAI_API_BASE_URL = "https://api.openai.com/v1";
export const GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta";

export const DEFAULT_OPENAI_MODEL = "gpt-4o-mini";
export const DEFAULT_GEMINI_MODEL = "gemini-1.5-flash";

export const DEFAULT_TEMPERATURE = 0.7;
export const DEFAULT_MAX_TOKENS = 1024;

export const REQUEST_TIMEOUT_MS = 60_000;

// Maximum characters returned to the agent before truncation kicks in.
export const CHARACTER_LIMIT = 25_000;
