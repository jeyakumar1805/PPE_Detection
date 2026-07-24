/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          0: "#0A0D12",
          1: "#12161F",
          2: "#1A1F2B",
          border: "#262C3A",
        },
        accent: {
          DEFAULT: "#5B7FFF",
          hover: "#7093FF",
        },
        danger: "#F04C4C",
        warning: "#F2A93B",
        success: "#3ECF8E",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      backdropBlur: {
        xs: "2px",
      },
      borderRadius: {
        xl: "14px",
      },
    },
  },
  plugins: [],
};
