import { z } from "zod";

export const ModelAnswerSchema = z.object({
  provider: z.enum(["chatgpt", "gemini"]),
  model: z.string(),
  text: z.string(),
  finishReason: z.string().optional(),
  usage: z
    .object({
      promptTokens: z.number().optional(),
      completionTokens: z.number().optional(),
      totalTokens: z.number().optional(),
    })
    .optional(),
});
