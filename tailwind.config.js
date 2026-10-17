/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0F6E56',
          50:  '#E8F4F1',
          100: '#C5E3DB',
          200: '#9DCFC4',
          300: '#6EBCAD',
          400: '#3DAB99',
          500: '#0F6E56',
          600: '#0C5C47',
          700: '#094B39',
          800: '#073B2C',
          900: '#042A1F',
        },
        accent: {
          DEFAULT: '#D97706',
          50:  '#FEF3C7',
          100: '#FDE68A',
          200: '#FCD34D',
          300: '#FBBF24',
          400: '#F59E0B',
          500: '#D97706',
          600: '#B45309',
          700: '#92400E',
        },
        neutral: {
          bg:      '#F7F6F3',
          surface: '#FFFFFF',
          border:  '#E2E8F0',
          muted:   '#94A3B8',
          body:    '#374151',
          heading: '#1A2332',
        },
        danger: '#DC2626',
        info:   '#185FA5',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      fontSize: {
        base: ['17px', { lineHeight: '1.7' }],
        sm:   ['15px', { lineHeight: '1.6' }],
        lg:   ['19px', { lineHeight: '1.65' }],
        xl:   ['22px', { lineHeight: '1.5' }],
        '2xl':['26px', { lineHeight: '1.45' }],
        '3xl':['32px', { lineHeight: '1.35' }],
        '4xl':['40px', { lineHeight: '1.25' }],
      },
      spacing: {
        '4.5': '1.125rem',
        '18':  '4.5rem',
        '22':  '5.5rem',
      },
      borderRadius: {
        DEFAULT: '0.5rem',
        lg: '0.75rem',
        xl: '1rem',
        '2xl': '1.25rem',
      },
      boxShadow: {
        soft: '0 1px 4px 0 rgba(0,0,0,0.06), 0 4px 12px 0 rgba(0,0,0,0.04)',
        card: '0 2px 8px 0 rgba(15,110,86,0.08)',
      },
    },
  },
  plugins: [],
}
