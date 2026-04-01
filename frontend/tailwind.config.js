/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark premium entertainment theme
        'brand': {
          'dark': '#0f172a',
          'darker': '#020617',
          'accent': '#e11d48',
          'accent-light': '#f43f5e',
          'secondary': '#8b5cf6',
          'text': '#f1f5f9',
          'text-muted': '#cbd5e1',
        },
      },
      backgroundColor: {
        'gradient-dark': 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)',
      }
    },
  },
  plugins: [],
}
