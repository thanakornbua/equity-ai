import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: "#f8fafc",
        foreground: "#0f172a",
        border: "#dbe3ef",
        muted: "#64748b",
        panel: "#ffffff"
      }
    }
  },
  plugins: []
};

export default config;

