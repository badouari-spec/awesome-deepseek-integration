import axios from "axios";

export function handleApiError(provider: string, error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.response) {
      const status = error.response.status;
      const body = JSON.stringify(error.response.data);
      switch (status) {
        case 401:
          return `Error: ${provider} rejected the API key (401 Unauthorized). Check that the required environment variable is set to a valid key.`;
        case 403:
          return `Error: ${provider} denied access (403 Forbidden). Details: ${body}`;
        case 404:
          return `Error: ${provider} model not found (404). Check that the model name is correct. Details: ${body}`;
        case 429:
          return `Error: ${provider} rate limit or quota exceeded (429). Please wait before retrying.`;
        default:
          return `Error: ${provider} request failed with status ${status}. Details: ${body}`;
      }
    } else if (error.code === "ECONNABORTED") {
      return `Error: ${provider} request timed out.`;
    }
    return `Error: ${provider} request failed: ${error.message}`;
  }
  return `Error: Unexpected error calling ${provider}: ${error instanceof Error ? error.message : String(error)}`;
}

export function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(
      `Missing required environment variable ${name}. Set it before starting multi-model-mcp-server.`
    );
  }
  return value;
}
