/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        cyber: {
          darker: "#030014",
          dark: "#0b0f19",
          card: "#111827",
          border: "#1f2937",
          primary: "#8b5cf6",
          secondary: "#6366f1",
          success: "#10b981",
          warning: "#f59e0b",
          error: "#ef4444"
        }
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"]
      }
    },
  },
  plugins: [],
}
