import { NextRequest, NextResponse } from "next/server";

// Proxy server-side: browser goi /api/chat (cung origin, KHONG kem token) ->
// server them Bearer token (secret o ENV, luat #1/#2) roi goi RAG API tren may chu.
// Token KHONG BAO GIO ra browser.
export async function POST(req: NextRequest) {
  const base = process.env.RAG_API_URL;
  const token = process.env.RAG_API_TOKEN;
  if (!base || !token) {
    return NextResponse.json(
      { error: "Chưa cấu hình RAG_API_URL / RAG_API_TOKEN trên server." },
      { status: 503 },
    );
  }

  let question = "";
  try {
    question = String((await req.json())?.question ?? "").trim();
  } catch {
    return NextResponse.json({ error: "Body JSON không hợp lệ." }, { status: 400 });
  }
  if (!question) {
    return NextResponse.json({ error: "Thiếu câu hỏi." }, { status: 400 });
  }

  try {
    const r = await fetch(`${base.replace(/\/$/, "")}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ question }),
      // RAG + LLM co the lau (load model) -> timeout rong.
      signal: AbortSignal.timeout(300_000),
    });
    const data = await r.json().catch(() => ({ error: "RAG API trả về không phải JSON." }));
    return NextResponse.json(data, { status: r.status });
  } catch (e) {
    const msg = e instanceof Error && e.name === "TimeoutError"
      ? "RAG API quá thời gian chờ (model đang tải?)."
      : "Không gọi được RAG API (kiểm tra RAG_API_URL / máy chủ API đang chạy?).";
    return NextResponse.json({ error: msg }, { status: 502 });
  }
}
