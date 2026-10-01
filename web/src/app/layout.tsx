import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Hỏi đáp pháp luật lao động & BHXH",
  description: "Trợ lý pháp luật lao động – tiền lương – BHXH (Graph RAG, luật hiện hành, có trích dẫn).",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body>{children}</body>
    </html>
  );
}
