import OpenAI from "openai";
import { apiKey, openaiBaseURL, modelResponses } from "./common.mjs";

const client = new OpenAI({ apiKey, baseURL: openaiBaseURL, timeout: 180_000 });
const res = await client.responses.create({
  model: modelResponses,
  input: "Write a TypeScript SSE reconnect function with exponential backoff.",
});
console.log(res.output_text);
