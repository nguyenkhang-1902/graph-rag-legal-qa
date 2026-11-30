"use client";
import { useState } from "react";

type Citation = { article_id: string; is_entry_point: boolean; is_external: boolean };
type TemporalWarning = { so_hieu: string; kind: string; message: string };
type ChatResponse = {
  answer?: string;
  citation_path?: Citation[];
  temporal_warnings?: TemporalWarning[];
  hallucinated_citations?: string[];
  ungrounded_numbers?: string[];
  evidence_label?: string;
  evidence_label_text?: string;
  error?: string;
};

// Nhan can cu -> mau badge + icon. Khop 3 muc evidence.py.
const EVIDENCE_STYLE: Record<string, { cls: string; icon: string }> = {
  co_can_cu: { cls: "ok", icon: "🟢" },
  can_kiem_chung: { cls: "mid", icon: "🟡" },
  chua_du_can_cu: { cls: "low", icon: "🔴" },
};

export default function Home() {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [res, setRes] = useState<ChatResponse | null>(null);

  async function ask() {
    if (!question.trim() || loading) return;
    setLoading(true);
    setRes(null);
    try {
      const r = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      setRes(await r.json());
    } catch {
      setRes({ error: "Lỗi mạng khi gọi máy chủ." });
    } finally {
      setLoading(false);
    }
  }

  // Trich dan luat hien hanh (loai external = van ban ngoai corpus).
  const cites = (res?.citation_path ?? []).filter((c) => !c.is_external);

  return (
    <main>
      <h1>Hỏi đáp pháp luật lao động & BHXH</h1>
      <p className="sub">Trả lời theo luật hiện hành, kèm trích dẫn Điều/Khoản để kiểm chứng.</p>

      <textarea
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ví dụ: Lao động nữ được nghỉ thai sản bao lâu?"
        onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) ask(); }}
      />
      <br />
      <button onClick={ask} disabled={loading}>
        {loading ? "Đang tra cứu…" : "Hỏi (Ctrl+Enter)"}
      </button>

      {res?.error && <div className="box danger err">⚠️ {res.error}</div>}

      {res?.answer && (
        <>
          {res.evidence_label && (() => {
            const style = EVIDENCE_STYLE[res.evidence_label];
            return (
              <div className={`badge ${style?.cls ?? ""}`}>
                {style?.icon ? `${style.icon} ` : ""}{res.evidence_label_text ?? res.evidence_label}
              </div>
            );
          })()}

          <div className="answer">{res.answer}</div>

          {res.ungrounded_numbers && res.ungrounded_numbers.length > 0 && (
            <div className="box warn">
              <b>🔢 Số liệu cần kiểm chứng</b> (không thấy trong đoạn luật đã trích):{" "}
              {res.ungrounded_numbers.join(", ")}
            </div>
          )}

          {res.temporal_warnings && res.temporal_warnings.length > 0 && (
            <div className="box warn">
              <b>⏳ Lưu ý hiệu lực:</b>
              <ul>{res.temporal_warnings.map((w, i) => <li key={i}>{w.message}</li>)}</ul>
            </div>
          )}

          {res.hallucinated_citations && res.hallucinated_citations.length > 0 && (
            <div className="box danger">
              <b>⚠️ Trích dẫn cần kiểm chứng</b> (không có trong dữ liệu đã nạp):{" "}
              {res.hallucinated_citations.join(", ")}
            </div>
          )}

          {cites.length > 0 && (
            <div className="box cite">
              <b>📎 Trích dẫn:</b>
              <ul>{cites.map((c) => (
                <li key={c.article_id}><code>{c.article_id}</code>{c.is_entry_point ? " (trọng tâm)" : ""}</li>
              ))}</ul>
            </div>
          )}
        </>
      )}

      <p className="disclaimer">
        ⚠️ Đây là công cụ tham khảo, <b>không thay thế tư vấn pháp lý chính thức</b>.
        Luôn kiểm chứng với nguồn gốc tại vbpl.vn.
      </p>
    </main>
  );
}
