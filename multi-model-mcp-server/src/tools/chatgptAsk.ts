import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import { DEFAULT_OPENAI_MODEL } from "../constants.js";
import { askChatGpt } from "../services/openai.js";
import { handleApiError } from "../services/errors.js";
import { formatAnswer } from "../services/format.js";
import { ModelAnswerSchema } from "../schemas/modelAnswer.js";

const ChatGptAskInputSchema = z
  .object({
    prompt: z
      .string()
      .min(1, "Prompt must not be empty")
      .describe("The question or instruction to send to ChatGPT"),
    system_prompt: z
      .string()
      .optional()
      .describe("Optional system instruction to steer ChatGPT's behavior"),
    model: z
      .string()
      .default(DEFAULT_OPENAI_MODEL)
      .describe(
        `OpenAI model to use, e.g. "gpt-4o", "gpt-4o-mini", "o1" (default: "${DEFAULT_OPENAI_MODEL}")`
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

type ChatGptAskInput = z.infer<typeof ChatGptAskInputSchema>;

export function registerChatGptAskTool(server: McpServer): void {
  server.registerTool(
    "chatgpt_ask",
    {
      title: "Ask ChatGPT",
      description: `Send a prompt to OpenAI's ChatGPT and return its answer.

Use this to get a second opinion from ChatGPT, delegate a sub-task to it, or compare its output against Claude's own answer.

Requires the OPENAI_API_KEY environment variable to be set.

Args:
  - prompt (string, required): The question or instruction to send.
  - system_prompt (string, optional): System instruction to steer the model.
  - model (string, optional): OpenAI model name (default: "${DEFAULT_OPENAI_MODEL}").
  - temperature (number, optional): 0-2 sampling temperature.
  - max_tokens (number, optional): Maximum response length in tokens.

Returns: Markdown text with ChatGPT's answer and token usage.`,
      inputSchema: ChatGptAskInputSchema.shape,
      outputSchema: ModelAnswerSchema.shape,
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: true,
      },
    },
    async (params: ChatGptAskInput) => {
      try {
        const answer = await askChatGpt({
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
            { type: "text" as const, text: handleApiError("ChatGPT", error) },
          ],
          isError: true,
        };
      }
    }
  );
}
