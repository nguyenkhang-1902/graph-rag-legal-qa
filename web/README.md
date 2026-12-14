# web — Frontend hỏi-đáp pháp luật lao động & BHXH

Next.js 15 (App Router). Gọi **RAG API** (FastAPI trên máy chủ) qua **proxy server-side**
`/api/chat` — token (`RAG_API_TOKEN`) chỉ ở server, không bao giờ ra browser.

> KHÔNG phải nk-desk, KHÔNG phải lương-ngày. App riêng, nhúng vào NK Desk sau
> bằng **AppLink** (admin bấm trên UI nk-desk, không sửa code nk-desk).

## Chạy local (dev, trên máy chủ)
```bash
cd web
cp .env.example .env.local   # điền RAG_API_URL + RAG_API_TOKEN (khớp backend)
npm install
npm run dev                  # http://localhost:3100
```
Backend phải đang chạy: `uvicorn app.serving.api:app --port 8000` (máy chủ) với cùng `RAG_API_TOKEN`.

## Chạy bằng Docker (trong VM Multipass trên máy chủ)
```bash
docker build -t nk-rag-web ./web
docker run -d --name nk-rag-web -p 3100:3100 \
  -e RAG_API_URL="http://<IP-may-chu>:8000" -e RAG_API_TOKEN="<token>" nk-rag-web
# gỡ: docker rm -f nk-rag-web
```

## Biến môi trường
| Biến | Ý nghĩa |
|---|---|
| `RAG_API_URL` | URL FastAPI trên máy chủ (vd `http://192.168.1.50:8000`) |
| `RAG_API_TOKEN` | Bearer token, **khớp** `RAG_API_TOKEN` của backend. CHỈ server. |
