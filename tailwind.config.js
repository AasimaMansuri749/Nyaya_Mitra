/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  // Button.jsx and Badge.jsx build these class names dynamically ('btn-' + variant),
  // so Tailwind cannot find them in the source. Keep them in the stylesheet.
  safelist: [
    'btn-primary', 'btn-secondary', 'btn-accent', 'btn-ghost',
    'badge-primary', 'badge-accent', 'badge-info', 'badge-muted',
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

        // --- Ask Nyaya page tokens (values live in src/index.css under .nm-chat) ---
        // Namespaced "nm-*" so they never override the global theme used by other pages.
        nm: {
          bg:              'var(--nm-bg)',
          surface:         'var(--nm-surface)',
          subtle:          'var(--nm-subtle)',
          border:          'var(--nm-border)',
          'border-strong': 'var(--nm-border-strong)',
          text:            'var(--nm-text)',
          'text-2':        'var(--nm-text-2)',
          muted:           'var(--nm-muted)',
          accent:          'var(--nm-accent)',
          'accent-hover':  'var(--nm-accent-hover)',
          'accent-soft':   'var(--nm-accent-soft)',
          ring:            'var(--nm-ring)',
          focus:           'var(--nm-focus)',
          'on-accent':     'var(--nm-on-accent)',
          danger:          'var(--nm-danger)',
          'danger-soft':   'var(--nm-danger-soft)',
        },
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

        // Ask Nyaya page type scale
        'nm-xs':      ['var(--nm-fs-xs)',      { lineHeight: '1.5' }],
        'nm-sm':      ['var(--nm-fs-sm)',      { lineHeight: '1.5' }],
        'nm-base':    ['var(--nm-fs-base)',    { lineHeight: '1.6' }],
        'nm-title':   ['var(--nm-fs-title)',   { lineHeight: '1.3' }],
      },
      spacing: {
        '4.5': '1.125rem',
        '18':  '4.5rem',
        '22':  '5.5rem',

        // Ask Nyaya page spacing + control sizes
        'nm-0': 'var(--nm-space-0)',
        'nm-1': 'var(--nm-space-1)',
        'nm-2': 'var(--nm-space-2)',
        'nm-3': 'var(--nm-space-3)',
        'nm-4': 'var(--nm-space-4)',
        'nm-5': 'var(--nm-space-5)',
        'nm-6': 'var(--nm-space-6)',
        'nm-7': 'var(--nm-space-7)',
        'nm-8': 'var(--nm-space-8)',
        'nm-control-sm': 'var(--nm-control-sm)',
        'nm-icon-box':   'var(--nm-icon-box)',
        'nm-icon-btn':   'var(--nm-icon-btn)',
      },
      borderRadius: {
        DEFAULT: '0.5rem',
        lg: '0.75rem',
        xl: '1rem',
        '2xl': '1.25rem',

        // Ask Nyaya page radius
        'nm-sm': 'var(--nm-radius-sm)',
        'nm-md': 'var(--nm-radius-md)',
        'nm-lg': 'var(--nm-radius-lg)',
        'nm-xl': 'var(--nm-radius-xl)',
      },
      boxShadow: {
        soft: '0 1px 4px 0 rgba(0,0,0,0.06), 0 4px 12px 0 rgba(0,0,0,0.04)',
        card: '0 2px 8px 0 rgba(15,110,86,0.08)',
        'nm-pop': 'var(--nm-shadow-pop)',
      },
      transitionDuration: {
        nm: 'var(--nm-dur)',
      },
      maxWidth: {
        'nm-content': 'var(--nm-content)',
        'nm-wide':    'var(--nm-wide)',
      },
      fontFamily: {
        nm: ['var(--nm-font)'],
      },
    },
  },
  plugins: [],
}
