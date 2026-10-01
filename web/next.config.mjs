/** @type {import('next').NextConfig} */
const nextConfig = {
  // Build standalone -> Docker image nho (chi copy .next/standalone + static).
  output: "standalone",
};

export default nextConfig;
