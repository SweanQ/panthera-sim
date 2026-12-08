# Panthera Frontend

React + Vite application kept separate from the Laravel application at the repository root.

## Requirements

- Node.js 20.19+ or 22.12+
- npm

## Development

```bash
cd frontend
npm ci
npm run dev
```

Vite listens on `http://localhost:5173`. The port is intentionally fixed to match the project Kanban acceptance criteria.

## Production build

```bash
npm run build
npm run preview
```

## Structure

```text
frontend/
├── public/
├── src/
│   ├── assets/
│   ├── App.jsx
│   ├── main.jsx
│   └── styles.css
├── index.html
├── package.json
└── vite.config.js
```

## Assets

The logo and product images in `src/assets` come from `static/assets` in the provided `Panthera-React.zip`. This change does not include the Python backend, database, Vercel files, or prototype source.

## Laravel integration

The frontend is currently an independent Vite app. Connect it to Laravel only after the backend API and CORS work is merged into `dev`. Do not change the root Laravel Vite configuration for this separate frontend.
