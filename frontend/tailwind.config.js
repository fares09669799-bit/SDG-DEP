/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"IBM Plex Sans Arabic"', '"IBM Plex Sans"', 'system-ui', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      colors: {
        canvas: {
          light: '#F6F7F5',
          dark: '#0D151E',
        },
        surface: {
          light: '#FFFFFF',
          dark: '#141F2B',
        },
        subtle: {
          light: '#EEF1F4',
          dark: '#1B2938',
        },
        ink: {
          light: '#131D26',
          dark: '#E6EDF5',
        },
        muted: {
          light: '#52606D',
          dark: '#9FB0C2',
        },
        border: {
          light: '#DCE1E5',
          dark: '#243447',
        },
        brand: {
          DEFAULT: '#163A5F',
          light: '#1F5287',
          dark: '#60A5FA',
        },
        emerald: {
          research: '#1F6E5C',
        },
        epistemic: {
          observed: '#1D4ED8',
          estimated: '#6D28D9',
          derived: '#0E7490',
          revised: '#B45309',
          risk: '#9F1239',
          experimental: '#C2410C',
        },
      },
    },
  },
  plugins: [],
};
