import axios from "axios";
import {
  DEFAULT_GEMINI_MODEL,
  DEFAULT_MAX_TOKENS,
  DEFAULT_TEMPERATURE,
  GEMINI_API_BASE_URL,
  REQUEST_TIMEOUT_MS,
} from "../constants.js";
import { AskModelParams, ModelAnswer } from "../types.js";
import { requireEnv } from "./errors.js";

interface GeminiGenerateContentResponse {
  candidates?: Array<{
    content?: { parts?: Array<{ text?: string }> };
    finishReason?: string;
  }>;
  usageMetadata?: {
    promptTokenCount?: number;
    candidatesTokenCount?: number;
    totalTokenCount?: number;
  };
}

export async function askGemini(params: AskModelParams): Promise<ModelAnswer> {
  const apiKey = requireEnv("GEMINI_API_KEY");
  const model = params.model ?? DEFAULT_GEMINI_MODEL;

  const response = await axios.post<GeminiGenerateContentResponse>(
    `${GEMINI_API_BASE_URL}/models/${model}:generateContent`,
    {
      contents: [{ role: "user", parts: [{ text: params.prompt }] }],
      ...(params.systemPrompt
        ? { systemInstruction: { parts: [{ text: params.systemPrompt }] } }
        : {}),
      generationConfig: {
        temperature: params.temperature ?? DEFAULT_TEMPERATURE,
        maxOutputTokens: params.maxTokens ?? DEFAULT_MAX_TOKENS,
      },
    },
    {
      timeout: REQUEST_TIMEOUT_MS,
      headers: {
        "x-goog-api-key": apiKey,
        "Content-Type": "application/json",
      },
    }
  );

  const candidate = response.data.candidates?.[0];
  const text =
    candidate?.content?.parts?.map((part) => part.text ?? "").join("") ?? "";
  const usage = response.data.usageMetadata;

  return {
    provider: "gemini",
    model,
    text,
    finishReason: candidate?.finishReason,
    usage: usage
      ? {
          promptTokens: usage.promptTokenCount,
          completionTokens: usage.candidatesTokenCount,
          totalTokens: usage.totalTokenCount,
        }
      : undefined,
  };
}
