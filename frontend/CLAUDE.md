# frontend/

## Purpose
Next.js 16 dashboard for doctors, deployed to Vercel.

## Contents
- `src/`: the application source.
- `package.json`: scripts `dev`, `build`, `start`, `lint`.
- `next.config.ts`: Next.js settings, currently empty.
- `tsconfig.json`: TypeScript settings.
- `eslint.config.mjs`: lint rules.
- `postcss.config.mjs`: loads Tailwind CSS 4.
- `vercel.json`: Vercel build commands.
- `.env.example`: `NEXT_PUBLIC_API_URL`, the backend address.
- `.gitignore`: frontend-only ignores.
- `README.md`: the unchanged create-next-app text.
- `public/`: icons and the link preview image.

## How it fits in
Talks only to the backend, over plain `fetch`.
