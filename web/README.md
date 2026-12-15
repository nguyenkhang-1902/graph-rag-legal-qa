# web — Giao diện hỏi đáp pháp luật Lao động & BHXH

Giao diện chat viết bằng **Next.js 15 (App Router)** cho [RAG API](../README.md) (FastAPI `POST /chat`).

Trình duyệt **không gọi thẳng** RAG API. Mọi câu hỏi đi qua route proxy phía server `/api/chat`, nên Bearer token (`RAG_API_TOKEN`) chỉ nằm trên server và không bao giờ lộ ra trình duyệt. Route `/api/health` dùng cho health check của container.

## Chạy local

Backend phải đang chạy trước, với cùng `RAG_API_TOKEN`:

```bash
uvicorn app.serving.api:app --port 8000
```

Sau đó chạy giao diện:

```bash
cd web
cp .env.example .env.local   # điền RAG_API_URL + RAG_API_TOKEN
npm install
npm run dev                  # http://localhost:3100
```

## Chạy bằng Docker

Image dùng chế độ Next.js standalone, nên kích thước nhỏ.

```bash
docker build -t rag-legal-web ./web
docker run -d --name rag-legal-web -p 3100:3100 \
  -e RAG_API_URL="http://host.docker.internal:8000" \
  -e RAG_API_TOKEN="<token>" \
  rag-legal-web
# gỡ: docker rm -f rag-legal-web
```

> Nếu backend chạy trên một máy khác, đặt `RAG_API_URL` thành địa chỉ máy đó, ví dụ `http://<ip-backend>:8000`.

## Biến môi trường

| Biến | Ý nghĩa |
|---|---|
| `RAG_API_URL` | URL của RAG API, mặc định `http://localhost:8000` |
| `RAG_API_TOKEN` | Bearer token, phải **trùng** với `RAG_API_TOKEN` của backend. Chỉ đặt ở server, **không** dùng tiền tố `NEXT_PUBLIC_` |
