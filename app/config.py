"""Config trung tâm cho graph-rag-legal-qa (T004).

Constitution Điều 4 (hằng số qua config, đọc từ `.env`, không hard-code
rải rác trong code). Mọi ngưỡng/hằng số dùng ở nhiều module (số hop
traverse, ngưỡng similarity, batch size ingest, kết nối Neo4j/Ollama/
Chroma) PHẢI đọc qua module này, không đọc `os.environ` trực tiếp ở nơi
khác.

Giá trị mặc định khớp `.env.example`. `INGEST_BATCH_SIZE=200` là giá trị
khởi điểm (xem `research.md` ADR-002 và `CHECKLIST-GRAPHRAG-DUYET.md` D1)
— sẽ điều chỉnh sau khi đo throughput LLM extraction thật trên 100-200
văn bản đầu, không phải giá trị cuối cùng.
"""
import os

from dotenv import load_dotenv

load_dotenv()

# --- Retrieval / traversal (spec.md FR-005, FR-004) ---
MAX_HOP: int = int(os.getenv("MAX_HOP", "2"))
# 0.60 (ha tu 0.65) - do lai tren corpus BHXH rebuild 2026-12: 0.65 loc oan
# 2 gold dung o sim 0.62-0.64 (vd 12-2022-nd-cp_dieu-39 @0.636 la gold xu
# phat nhung bi cat -> entry=0). Ha 0.60: QA 82.7%->83.6%, recall@5 giu 100%,
# OOS refusal giu 100%, KHONG regression. Nut that gio o generation 7B + do
# phu corpus, khong con o nguong dense. (Lich su: 0.75->0.65 o T017 ADR-004.)
SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.60"))

# So Article toi da dua vao ngu canh cho LLM (T028). 10 KHONG phai so tuy y -
# do that tren 793 cau Zalo gold cho thay recall BAO HOA dung o day:
#   k        4      6      8     10     12     15     20
#   Recall 71.1%  74.0%  75.2%  75.4%  75.4%  75.4%  75.4%
# Sau khi them vector cap Khoan, so ung vien trung binh tang 6.0 -> 17.1
# Article/cau hoi. Cat o 10 KHONG MAT GI ve recall ma giam 41% luong ngu canh
# (LLM nhanh hon, it nhieu hon). Doi so nay thi PHAI do lai, khong doan.
MAX_CONTEXT_ARTICLES: int = int(os.getenv("MAX_CONTEXT_ARTICLES", "10"))
# Tran ky tu MOI khoi ngu canh. Co Dieu dai bat thuong (51/2024 Dieu 1 = 45k
# ky tu, ca mot luat sua doi) -> prompt vuot OLLAMA_NUM_CTX -> Ollama cat AM
# THAM phan dau (mat ca huong dan + cau hoi) -> LLM lap rac. Median Dieu ~1k.
MAX_BLOCK_CHARS: int = int(os.getenv("MAX_BLOCK_CHARS", "3000"))

# --- Ingest (spec.md FR-008 / research.md ADR-002) ---
INGEST_BATCH_SIZE: int = int(os.getenv("INGEST_BATCH_SIZE", "200"))

# --- Neo4j (constitution Điều 10 — auth luôn bật, credentials qua .env) ---
NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "changeme")

# --- Ollama (LLM local, constitution "Nền tảng & hạ tầng") ---
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")
# num_ctx: cua so ngu canh Ollama. Mac dinh qwen2.5 chi 2048/4096 -> 10 Dieu
# luat (co Dieu dai) VUOT -> ngu canh bi CAT AM THAM -> LLM tra loi lech/lan
# (vd nham "Luat 2014"). Dat 8192 de chua du ngu canh + prompt. temperature
# thap de tra loi bam ngu canh, it bia (P3).
OLLAMA_NUM_CTX: int = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
OLLAMA_TEMPERATURE: float = float(os.getenv("OLLAMA_TEMPERATURE", "0.2"))
# Timeout mot lan goi Ollama generate. Mac dinh 120s du cho lan dau (load
# model ~12s). Tang khi chay batch (vd eval) tren may cham/tranh chap GPU:
# bge-m3 + qwen-7b co the vuot 6GB VRAM -> Ollama reload model giua cac lan
# goi -> tung lan cham hon. Override bang env OLLAMA_TIMEOUT_SECONDS.
OLLAMA_TIMEOUT_SECONDS: float = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))

# --- API auth (KT-TOKEN-001, luat #1/#3) ---
# Bearer token bao ve HTTP endpoint /chat. Secret CHI o ENV (khong UI/DB/repo).
# Rong = fail-closed: endpoint HTTP tra 503 (khong mo tran). Script eval/smoke
# goi ham chat() truc tiep (khong qua HTTP) nen khong bi chan.
RAG_API_TOKEN: str = os.getenv("RAG_API_TOKEN", "")

# --- Phien ban theo thoi gian (spec 004) ---
# true = kho v2 (moi Dieu nhieu phien ban tu/den): loc Chroma theo ngay ap dung + ghi chu chuyen tiep.
# false = hanh vi truoc spec 004 (kho v1 khong co tu/den) -> quay lai v1 chi can doi .env.
TEMPORAL_ENABLED: bool = os.getenv("TEMPORAL_ENABLED", "false").lower() == "true"

# --- Temporal Resolver (GĐ2) ---
# Ngay "hom nay" de so voi ngay_hieu_luc/ngay_het_hieu_luc cua van ban khi
# canh bao phap ly. Rong = dung ngay thuc (date.today()). Dat ISO YYYY-MM-DD
# de test deterministic (vd gia lap truoc/sau ngay chuyen tiep luat).
TEMPORAL_TODAY: str = os.getenv("TEMPORAL_TODAY", "")
TRANSITION_WARNING_MONTHS: int = int(os.getenv("TRANSITION_WARNING_MONTHS", "24"))
TEMPORAL_COVERAGE_START: str = os.getenv("TEMPORAL_COVERAGE_START", "2016-01-01")

# --- Reranker (cross-encoder, P3) ---
# Sau entry-point (dense) + traversal, cham diem lai ung vien theo query bang
# cross-encoder -> Dieu dung trong tam len dau truoc khi cat MAX_CONTEXT_ARTICLES
# (giai quyet Q bam Dieu phu). Model DA cache offline.
RERANK_ENABLED: bool = os.getenv("RERANK_ENABLED", "true").lower() == "true"
RERANKER_MODEL: str = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")
# "cuda" nhanh hon ~30-40 lan (do that RTX 3050 6GB: 0.7s thay vi 30s/cau) nhung phai
# di kem EMBEDDING_DEVICE=cpu, neu khong qwen-7b (Ollama) bi day bot khoi GPU va viet cham.
# Het VRAM -> tu lui ve CPU. Mac dinh "cpu": an toan cho may khong co/it VRAM.
RERANKER_DEVICE: str = os.getenv("RERANKER_DEVICE", "cpu")
RERANKER_MAX_LENGTH: int = int(os.getenv("RERANKER_MAX_LENGTH", "1024"))
# So ung vien fetch de rerank (rong hon MAX_CONTEXT_ARTICLES de reranker co
# du lua chon truoc khi cat).
RERANK_FETCH_K: int = int(os.getenv("RERANK_FETCH_K", "15"))

# --- Tra thang Dieu/van ban duoc neu ten (exact-citation lookup, spec 005) ---
# Cau hoi neu dich danh so hieu / "Dieu N Luat ..." -> ghim thang Dieu do len dau
# ngu canh truoc reranker (vector hay bo sot trich dan hien). Cau thuong giu
# nguyen duong vector. Mac dinh OFF toi khi A/B tren bo navigational chung minh loi.
EXACT_LOOKUP_ENABLED: bool = os.getenv("EXACT_LOOKUP_ENABLED", "false").lower() == "true"

# --- Kiem tra cau tu choi "Chua tim thay ... ve <y>" tu mau thuan (NLI) ---
# 7b hay tra loi 1 y roi lai noi "chua tim thay quy dinh ve <chinh y do>". Model NLI
# nho (CPU, <1s) xem phan tra loi phia tren da noi ve <y> chua -> roi thi bo cau tu choi.
# Mac dinh OFF cho toi khi hoi dong judge xac nhan do chinh xac (scripts/judge_refusals.py).
REFUSAL_NLI_ENABLED: bool = os.getenv("REFUSAL_NLI_ENABLED", "false").lower() == "true"
REFUSAL_NLI_MODEL: str = os.getenv("REFUSAL_NLI_MODEL", "MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7")
REFUSAL_NLI_THRESHOLD: float = float(os.getenv("REFUSAL_NLI_THRESHOLD", "0.5"))

# --- Tach cau hoi nhieu y (specs/003) ---
# Bo loc re nghi nhieu y -> 1 loi goi LLM JSON phan loai don/doc_lap/noi_tiep
# -> moi y chay pipeline rieng voi ngu canh nho hon. OFF toi khi eval A/B dat.
DECOMPOSE_ENABLED: bool = os.getenv("DECOMPOSE_ENABLED", "false").lower() == "true"
DECOMPOSE_MAX_PARTS: int = int(os.getenv("DECOMPOSE_MAX_PARTS", "4"))

# --- Them dau lai cho cau hoi go khong dau (docs/cau-hoi-khong-dau.md) ---
# Ti le am tiet co dau duoi nguong -> chon dau theo cap tu cua kho luat truoc moi buoc khac (khong goi model).
# 0.4: 289 cau co dau (khong tinh nguon cua bo test khoa) thap nhat la 0.46 -> khong cau co dau nao bi dung toi.
REACCENT_ENABLED: bool = os.getenv("REACCENT_ENABLED", "false").lower() == "true"
REACCENT_MAX_ACCENTED_RATIO: float = float(os.getenv("REACCENT_MAX_ACCENTED_RATIO", "0.4"))

# --- HyDE (Hypothetical Document Embeddings) ---
# Sinh câu trả lời giả định (văn phong luật) rồi ghép vào câu hỏi trước khi
# embed, để thu hẹp khoảng cách từ vựng câu-hỏi-đời-thường vs văn-bản-luật.
# Tốn +1 lời gọi Ollama/câu -> mặc định OFF, bật để A/B qua env.
HYDE_ENABLED: bool = os.getenv("HYDE_ENABLED", "false").lower() == "true"

# --- Che thong tin ca nhan trong cau hoi (docs/che-thong-tin-ca-nhan.md) ---
# Chi "false" moi tat: go sai gia tri thi van che.
PII_MASK_ENABLED: bool = os.getenv("PII_MASK_ENABLED", "true").lower() != "false"

# --- Bo tinh tat dinh (thue TNCN, tuoi nghi huu) qua tool calling ---
# Router noi chuan OpenAI-compatible: mac dinh Ollama local (/v1). Doi sang LLM
# cloud = doi 3 bien duoi (LUU Y: cau hoi co luong/thong tin ca nhan se ra ngoai).
CALC_TOOLS_ENABLED: bool = os.getenv("CALC_TOOLS_ENABLED", "true").lower() == "true"
CALC_ROUTER_BASE_URL: str = os.getenv("CALC_ROUTER_BASE_URL", f"{OLLAMA_BASE_URL}/v1")
CALC_ROUTER_MODEL: str = os.getenv("CALC_ROUTER_MODEL", OLLAMA_MODEL)
CALC_ROUTER_API_KEY: str = os.getenv("CALC_ROUTER_API_KEY", "")

# --- Chroma (vector store, chỉ dùng tìm entry-point — data-model.md) ---
CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
CHROMA_COLLECTION_NAME: str = os.getenv("CHROMA_COLLECTION_NAME", "legal_articles")

# --- Embedding (T009f — app/retrieval/embedder.py + scripts/backfill_embeddings.py,
# research.md sổ bẫy 12e: model reload crash trên Windows nếu không cache) ---
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
# Rong = tu chon (cuda neu co). "cpu" khi phuc vu /chat: 1 cau hoi embed ~0.2s, nhuong
# VRAM cho reranker. Embed ca kho van ban thi dat lai "cuda" cho lan chay do.
EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "")
# Batch size cho embedding inference (T009f) — KHÁC với INGEST_BATCH_SIZE
# (batch số file ingest vào Neo4j/checkpoint): đây là batch số text đưa vào
# 1 lần gọi model, throughput characteristics khác nhau, không gộp chung.
EMBED_BATCH_SIZE: int = int(os.getenv("EMBED_BATCH_SIZE", "32"))
# Tran tong ky tu moi lan upsert phien ban (scripts/embed_versions.py) - gioi han RAM khi Dieu rat dai.
EMBED_MAX_BATCH_CHARS: int = int(os.getenv("EMBED_MAX_BATCH_CHARS", "200000"))
