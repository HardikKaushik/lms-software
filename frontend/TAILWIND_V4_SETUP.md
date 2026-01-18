# Tailwind CSS v4 Setup

## Changes Made

1. **Installed `@tailwindcss/postcss`** - Required PostCSS plugin for Tailwind v4
2. **Updated `postcss.config.js`** - Changed from `tailwindcss` to `@tailwindcss/postcss`
3. **Updated `src/index.css`** - Changed from `@tailwind` directives to `@import "tailwindcss"`

## Configuration Files

### postcss.config.js
```js
export default {
  plugins: {
    '@tailwindcss/postcss': {},
    autoprefixer: {},
  },
}
```

### src/index.css
```css
@import "tailwindcss";

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
```

## Tailwind v4 Changes

- Uses `@import "tailwindcss"` instead of `@tailwind` directives
- Requires `@tailwindcss/postcss` package
- `tailwind.config.js` is still supported for customization

