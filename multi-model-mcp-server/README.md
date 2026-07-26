# multi-model-mcp-server

An [MCP](https://modelcontextprotocol.io) server that lets **Claude Code interact with other LLMs** — OpenAI's ChatGPT and Google's Gemini — directly from a conversation. Claude can ask either model a question, delegate a sub-task to it, or run the same prompt against both and compare the answers side by side.

## Tools

| Tool | Description |
| --- | --- |
| `chatgpt_ask` | Send a prompt to OpenAI ChatGPT and return its answer. |
| `gemini_ask` | Send a prompt to Google Gemini and return its answer. |
| `compare_models` | Send the same prompt to ChatGPT and/or Gemini in parallel and return both answers together. |

Each tool accepts an optional `system_prompt`, `model`, `temperature`, and `max_tokens`. `compare_models` additionally accepts `providers` (a subset of `["chatgpt", "gemini"]`) and per-provider `chatgpt_model` / `gemini_model` overrides. If one provider fails or its API key is missing, `compare_models` still returns the other provider's answer along with the error for the failed one.

## Setup

1. Get API keys:
   - OpenAI: https://platform.openai.com/api-keys
   - Gemini (Google AI Studio): https://aistudio.google.com/apikey
2. Install and build:
   ```bash
   cd multi-model-mcp-server
   npm install
   npm run build
   ```
3. Register the server with Claude Code:
   ```bash
   claude mcp add multi-model -- node /absolute/path/to/multi-model-mcp-server/dist/index.js \
     --env OPENAI_API_KEY=sk-... \
     --env GEMINI_API_KEY=AIza...
   ```
   Or add it manually to your MCP client config:
   ```json
   {
     "mcpServers": {
       "multi-model": {
         "command": "node",
         "args": ["/absolute/path/to/multi-model-mcp-server/dist/index.js"],
         "env": {
           "OPENAI_API_KEY": "sk-...",
           "GEMINI_API_KEY": "AIza..."
         }
       }
     }
   }
   ```
   You only need to set the key(s) for the provider(s) you plan to use.

## Example

Once connected, ask Claude Code something like:

> Ask ChatGPT and Gemini what they think about this refactor, and compare their answers with your own.

Claude will call `compare_models` and reason over all three perspectives.

## Development

```bash
npm run dev    # run with tsx, auto-reload on changes
npm run build  # compile TypeScript to dist/
npm start      # run the compiled server
```
