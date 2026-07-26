#!/usr/bin/env node
/**
 * MCP server that lets Claude Code ask questions to OpenAI ChatGPT and
 * Google Gemini, and compare their answers to Claude's own.
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { registerChatGptAskTool } from "./tools/chatgptAsk.js";
import { registerGeminiAskTool } from "./tools/geminiAsk.js";
import { registerCompareModelsTool } from "./tools/compareModels.js";

const server = new McpServer({
  name: "multi-model-mcp-server",
  version: "1.0.0",
});

registerChatGptAskTool(server);
registerGeminiAskTool(server);
registerCompareModelsTool(server);

async function main(): Promise<void> {
  if (!process.env.OPENAI_API_KEY && !process.env.GEMINI_API_KEY) {
    console.error(
      "WARNING: Neither OPENAI_API_KEY nor GEMINI_API_KEY is set. " +
        "Set at least one so the corresponding tool(s) can reach their provider."
    );
  }

  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("multi-model-mcp-server running via stdio");
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
