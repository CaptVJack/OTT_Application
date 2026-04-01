# Movie Recommendation Frontend

React + Vite + TypeScript application for discovering movies based on personal preferences.

## Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── common/         # Buttons, cards, inputs, etc.
│   └── layout/         # Layout components
├── pages/              # Page components (onboarding flow)
├── services/           # API communication layer
├── store/              # Zustand state management
├── styles/             # Global CSS and Tailwind
├── types/              # TypeScript type definitions
├── utils/              # Utility functions
├── hooks/              # Custom React hooks
├── router.tsx          # React Router configuration
└── main.tsx            # Application entry point
```

## Installation

```bash
npm install
```

## Development

```bash
npm run dev
```

Server runs at `http://localhost:5173`

## Build

```bash
npm run build
```

## Type Checking

```bash
npm run type-check
```
