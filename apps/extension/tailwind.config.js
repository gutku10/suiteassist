/** @type {import('tailwindcss').Config} */
export default {
  content: ["./sidepanel.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#12160f",
          900: "#1c2418",
          800: "#2a3424",
          700: "#3b4733",
        },
        mist: {
          50: "#f4f1e8",
          100: "#ebe6d8",
          200: "#d9d1bc",
        },
        moss: {
          500: "#4f6b45",
          600: "#3f5637",
          700: "#31442b",
        },
        copper: {
          500: "#b56a3c",
          600: "#94562f",
        },
      },
      fontFamily: {
        display: ['"Fraunces"', "Georgia", "serif"],
        sans: ['"Figtree"', "Helvetica", "Arial", "sans-serif"],
      },
      boxShadow: {
        panel: "0 12px 32px rgba(18, 22, 15, 0.12)",
      },
      backgroundImage: {
        atmosphere:
          "radial-gradient(500px 280px at 0% 0%, rgba(181, 106, 60, 0.16), transparent 55%), radial-gradient(420px 240px at 100% 0%, rgba(79, 107, 69, 0.14), transparent 50%), linear-gradient(165deg, #f7f3ea 0%, #ebe4d4 45%, #e2ddcf 100%)",
      },
    },
  },
  plugins: [],
};
