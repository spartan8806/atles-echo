/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'echo-primary': '#6366f1',
        'echo-secondary': '#8b5cf6',
        'echo-dark': '#1e293b',
        'echo-darker': '#0f172a',
      },
    },
  },
  plugins: [],
}

