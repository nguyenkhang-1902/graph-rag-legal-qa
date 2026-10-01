import { NextResponse } from "next/server";

// Health check cho VM/container (docker healthcheck / kiem tra nhanh).
export function GET() {
  return NextResponse.json({
    ok: true,
    rag_api_configured: Boolean(process.env.RAG_API_URL && process.env.RAG_API_TOKEN),
  });
}
