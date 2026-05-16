import type { Config } from 'tailwindcss'

export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        // Ces noms deviendront "font-quadrillion" et "font-rez"
        quadrillion: ['Quadrillion', 'sans-serif'],
        rez: ['Rez', 'sans-serif'],
      },
    },
  },
  plugins: [],
} satisfies Config