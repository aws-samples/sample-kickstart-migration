import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'gradient-conic':
          'conic-gradient(from 180deg at 50% 50%, var(--tw-gradient-stops))',
        'aws-logo': "url('/aws-logo.png')",
        'customer-logo': "url('/aws-logo.png')",
      },
      colors: {
        'amzn-gold': '#ff9900',
        'grey-standard': '#767779',
        'light-grey': '#f3f6f9',
        'navy-blue': '#232f3e',
        'light-gold': '#febd69',
        'grey-disabled': '#d6dbdc'
      },
    },
  },
  plugins: [],
}
export default config
