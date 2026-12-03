import OpenAI from "openai";
import { apiKey, openaiBaseURL } from "./common.mjs";

const client = new OpenAI({ apiKey, baseURL: openaiBaseURL });
for await (const m of client.models.list()) console.log(m.id);
