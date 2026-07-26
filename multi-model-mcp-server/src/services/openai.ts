import axios from "axios";
import {
  DEFAULT_MAX_TOKENS,
  DEFAULT_OPENAI_MODEL,
  DEFAULT_TEMPERATURE,
  OPENAI_API_BASE_URL,
  REQUEST_TIMEOUT_MS,
} from "../constants.js";
import { AskModelParams, ModelAnswer } from "../types.js";
import { requireEnv } from "./errors.js";

interface OpenAIChatCompletionResponse {
  model: string;
  choices: Array<{
    message: { content: string };
    finish_reason: string;
  }>;
  usage?: {
    prompt_tokens?: number;
    completion_tokens?: number;
    total_tokens?: number;
  };
}

export async function askChatGpt(params: AskModelParams): Promise<ModelAnswer> {
  const apiKey = requireEnv("OPENAI_API_KEY");
  const model = params.model ?? DEFAULT_OPENAI_MODEL;

  const messages = [
    ...(params.systemPrompt
      ? [{ role: "system", content: params.systemPrompt }]
      : []),
    { role: "user", content: params.prompt },
  ];

  const response = await axios.post<OpenAIChatCompletionResponse>(
    `${OPENAI_API_BASE_URL}/chat/completions`,
    {
      model,
      messages,
      temperature: params.temperature ?? DEFAULT_TEMPERATURE,
      max_tokens: params.maxTokens ?? DEFAULT_MAX_TOKENS,
    },
    {
      timeout: REQUEST_TIMEOUT_MS,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
      },
    }
  );

  const choice = response.data.choices[0];
  return {
    provider: "chatgpt",
    model: response.data.model,
    text: choice?.message?.content ?? "",
    finishReason: choice?.finish_reason,
    usage: response.data.usage
      ? {
          promptTokens: response.data.usage.prompt_tokens,
          completionTokens: response.data.usage.completion_tokens,
          totalTokens: response.data.usage.total_tokens,
        }
      : undefined,
  };
}
