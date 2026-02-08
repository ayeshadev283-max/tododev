import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Enable static export for GitHub Pages
  output: 'export',

  // basePath for GitHub Pages project site - should match repo name
  basePath: '/chattodo',

  // Disable image optimization for static export
  images: {
    unoptimized: true,
  },

  // Better GitHub Pages compatibility
  trailingSlash: true,
};

export default nextConfig;
