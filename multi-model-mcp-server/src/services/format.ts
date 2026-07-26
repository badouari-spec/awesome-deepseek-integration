import { CHARACTER_LIMIT } from "../constants.js";
import { ModelAnswer } from "../types.js";

const PROVIDER_LABEL: Record<ModelAnswer["provider"], string> = {
  chatgpt: "ChatGPT (OpenAI)",
  gemini: "Gemini (Google)",
};

export function formatAnswer(answer: ModelAnswer): string {
  const lines = [
    `## ${PROVIDER_LABEL[answer.provider]} — ${answer.model}`,
    "",
    truncate(answer.text),
  ];
  if (answer.usage?.totalTokens !== undefined) {
    lines.push(
      "",
      `_Tokens: ${answer.usage.promptTokens ?? "?"} prompt + ${
        answer.usage.completionTokens ?? "?"
      } completion = ${answer.usage.totalTokens} total_`
    );
  }
  return lines.join("\n");
}

export function formatComparison(answers: ModelAnswer[]): string {
  return answers.map(formatAnswer).join("\n\n---\n\n");
}

function truncate(text: string): string {
  if (text.length <= CHARACTER_LIMIT) {
    return text;
  }
  return (
    text.slice(0, CHARACTER_LIMIT) +
    `\n\n[Response truncated from ${text.length} to ${CHARACTER_LIMIT} characters]`
  );
}
