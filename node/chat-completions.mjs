import OpenAI from "openai";
import { apiKey, openaiBaseURL, modelChat } from "./common.mjs";

const client = new OpenAI({ apiKey, baseURL: openaiBaseURL, timeout: 180_000 });
const messages = [{ role: "user", content: "Explain idempotent retries in one short paragraph." }];

if (process.argv.includes("--stream")) {
  const stream = await client.chat.completions.create({
    model: modelChat,
    messages,
    stream: true,
    stream_options: { include_usage: true },
  });
  for await (const chunk of stream) process.stdout.write(chunk.choices[0]?.delta?.content ?? "");
  console.log();
} else {
  const res = await client.chat.completions.create({ model: modelChat, messages });
  console.log(res.choices[0].message.content);
  console.log("usage:", res.usage);
}
