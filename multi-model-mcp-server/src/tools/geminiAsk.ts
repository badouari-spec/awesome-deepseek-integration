import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import { DEFAULT_GEMINI_MODEL } from "../constants.js";
import { askGemini } from "../services/gemini.js";
import { handleApiError } from "../services/errors.js";
import { formatAnswer } from "../services/format.js";
import { ModelAnswerSchema } from "../schemas/modelAnswer.js";

const GeminiAskInputSchema = z
  .object({
    prompt: z
      .string()
      .min(1, "Prompt must not be empty")
      .describe("The question or instruction to send to Gemini"),
    system_prompt: z
      .string()
      .optional()
      .describe("Optional system instruction to steer Gemini's behavior"),
    model: z
      .string()
      .default(DEFAULT_GEMINI_MODEL)
      .describe(
        `Gemini model to use, e.g. "gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0-flash" (default: "${DEFAULT_GEMINI_MODEL}")`
      ),
    temperature: z
      .number()
      .min(0)
      .max(2)
      .optional()
      .describe("Sampling temperature, 0-2 (default: 0.7)"),
    max_tokens: z
      .number()
      .int()
      .min(1)
      .max(8192)
      .optional()
      .describe("Maximum tokens in the response (default: 1024)"),
  })
  .strict();

type GeminiAskInput = z.infer<typeof GeminiAskInputSchema>;

export function registerGeminiAskTool(server: McpServer): void {
  server.registerTool(
    "gemini_ask",
    {
      title: "Ask Gemini",
      description: `Send a prompt to Google's Gemini and return its answer.

Use this to get a second opinion from Gemini, delegate a sub-task to it, or compare its output against Claude's own answer.

Requires the GEMINI_API_KEY environment variable to be set (a Google AI Studio API key).

Args:
  - prompt (string, required): The question or instruction to send.
  - system_prompt (string, optional): System instruction to steer the model.
  - model (string, optional): Gemini model name (default: "${DEFAULT_GEMINI_MODEL}").
  - temperature (number, optional): 0-2 sampling temperature.
  - max_tokens (number, optional): Maximum response length in tokens.

Returns: Markdown text with Gemini's answer and token usage.`,
      inputSchema: GeminiAskInputSchema.shape,
      outputSchema: ModelAnswerSchema.shape,
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: true,
      },
    },
    async (params: GeminiAskInput) => {
      try {
        const answer = await askGemini({
          prompt: params.prompt,
          systemPrompt: params.system_prompt,
          model: params.model,
          temperature: params.temperature,
          maxTokens: params.max_tokens,
        });
        return {
          content: [{ type: "text" as const, text: formatAnswer(answer) }],
          structuredContent: answer as unknown as Record<string, unknown>,
        };
      } catch (error) {
        return {
          content: [
            { type: "text" as const, text: handleApiError("Gemini", error) },
          ],
          isError: true,
        };
      }
    }
  );
}
