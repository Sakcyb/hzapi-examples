// Shared settings. Needs Node 20.6+ (npm scripts load ../.env with --env-file). Without a .env file,
// `export` the variables and run e.g. `node chat-completions.mjs` directly.
const need = (name) => {
  const v = (process.env[name] ?? "").trim();
  if (!v) {
    console.error(`Missing ${name}. Copy .env.example to .env (or export it) first.`);
    process.exit(1);
  }
  return v;
};

export const apiKey = need("HZAPI_API_KEY");
// Root address without /v1; OpenAI SDKs need /v1 appended.
const root = (process.env.HZAPI_BASE_URL ?? "https://api.hzapi.vip").replace(/\/+$/, "");
export const openaiBaseURL = `${root}/v1`;
export const modelChat = process.env.HZAPI_MODEL_CHAT ?? "deepseek-v4-pro";
export const modelResponses = process.env.HZAPI_MODEL_RESPONSES ?? "gpt-6.2-astra";
