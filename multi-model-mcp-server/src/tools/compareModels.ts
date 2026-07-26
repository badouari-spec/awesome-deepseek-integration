import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import { DEFAULT_GEMINI_MODEL, DEFAULT_OPENAI_MODEL } from "../constants.js";
import { askChatGpt } from "../services/openai.js";
import { askGemini } from "../services/gemini.js";
import { handleApiError } from "../services/errors.js";
import { formatComparison } from "../services/format.js";
import { ModelAnswerSchema } from "../schemas/modelAnswer.js";
import { ModelAnswer } from "../types.js";

const ProviderEnum = z.enum(["chatgpt", "gemini"]);

const CompareModelsInputSchema = z
  .object({
    prompt: z
      .string()
      .min(1, "Prompt must not be empty")
      .describe("The question or instruction to send to every selected model"),
    system_prompt: z
      .string()
      .optional()
      .describe("Optional system instruction applied to all queried models"),
    providers: z
      .array(ProviderEnum)
      .min(1)
      .default(["chatgpt", "gemini"])
      .describe(
        'Which models to query: any of "chatgpt", "gemini" (default: both)'
      ),
    chatgpt_model: z
      .string()
      .default(DEFAULT_OPENAI_MODEL)
      .describe(`OpenAI model to use when "chatgpt" is included (default: "${DEFAULT_OPENAI_MODEL}")`),
    gemini_model: z
      .string()
      .default(DEFAULT_GEMINI_MODEL)
      .describe(`Gemini model to use when "gemini" is included (default: "${DEFAULT_GEMINI_MODEL}")`),
    temperature: z
      .number()
      .min(0)
      .max(2)
      .optional()
      .describe("Sampling temperature applied to all queried models, 0-2 (default: 0.7)"),
    max_tokens: z
      .number()
      .int()
      .min(1)
      .max(8192)
      .optional()
      .describe("Maximum tokens in each model's response (default: 1024)"),
  })
  .strict();

type CompareModelsInput = z.infer<typeof CompareModelsInputSchema>;

const CompareModelsOutputSchema = z.object({
  answers: z.array(ModelAnswerSchema),
  errors: z.array(z.object({ provider: ProviderEnum, error: z.string() })),
});

export function registerCompareModelsTool(server: McpServer): void {
  server.registerTool(
    "compare_models",
    {
      title: "Compare ChatGPT and Gemini",
      description: `Send the same prompt to ChatGPT and/or Gemini in parallel and return their answers side by side, so Claude can compare, synthesize, or cross-check them.

Requires OPENAI_API_KEY for "chatgpt" and GEMINI_API_KEY for "gemini". If a provider's key is missing or its call fails, that provider's error is reported without failing the other provider's result.

Args:
  - prompt (string, required): The question or instruction to send to every selected model.
  - system_prompt (string, optional): System instruction applied to all queried models.
  - providers (array, optional): Subset of ["chatgpt", "gemini"] to query (default: both).
  - chatgpt_model / gemini_model (string, optional): Override the model used for each provider.
  - temperature (number, optional): 0-2 sampling temperature, applied to all queried models.
  - max_tokens (number, optional): Maximum response length in tokens, applied to all queried models.

Returns: Markdown with each model's answer, plus structured content with the raw answers and any per-provider errors.`,
      inputSchema: CompareModelsInputSchema.shape,
      outputSchema: CompareModelsOutputSchema.shape,
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: true,
      },
    },
    async (params: CompareModelsInput) => {
      const providers = [...new Set(params.providers)];

      const results = await Promise.allSettled(
        providers.map((provider) => {
          if (provider === "chatgpt") {
            return askChatGpt({
              prompt: params.prompt,
              systemPrompt: params.system_prompt,
              model: params.chatgpt_model,
              temperature: params.temperature,
              maxTokens: params.max_tokens,
            });
          }
          return askGemini({
            prompt: params.prompt,
            systemPrompt: params.system_prompt,
            model: params.gemini_model,
            temperature: params.temperature,
            maxTokens: params.max_tokens,
          });
        })
      );

      const answers: ModelAnswer[] = [];
      const errors: Array<{ provider: "chatgpt" | "gemini"; error: string }> = [];

      results.forEach((result, index) => {
        const provider = providers[index];
        if (result.status === "fulfilled") {
          answers.push(result.value);
        } else {
          errors.push({
            provider,
            error: handleApiError(
              provider === "chatgpt" ? "ChatGPT" : "Gemini",
              result.reason
            ),
          });
        }
      });

      const textParts: string[] = [];
      if (answers.length > 0) {
        textParts.push(formatComparison(answers));
      }
      if (errors.length > 0) {
        textParts.push(
          errors.map((e) => `**${e.provider}**: ${e.error}`).join("\n")
        );
      }

      return {
        content: [
          {
            type: "text" as const,
            text: textParts.join("\n\n---\n\n") || "No providers were queried.",
          },
        ],
        structuredContent: { answers, errors },
        isError: answers.length === 0 && errors.length > 0,
      };
    }
  );
}
