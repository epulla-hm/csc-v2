# YAML Rules Manager Frontend

A modern web application for uploading and managing multiple YAML configuration files, built with Preact and styled with Tailwind CSS and DaisyUI.

## Tech Stack

- **Framework**: Preact
- **Build Tool**: Vite
- **Styling**: Tailwind CSS v4
- **UI Components**: DaisyUI
- **Language**: TypeScript
- **Data Fetching**: SWR
- **State Management**: Preact Signals

## Requirements

- **Node.js**: v18+ recommended
- **Package Manager**: pnpm (preferred) or npm

## Installation

1. Clone the repository and navigate to the frontend directory
2. Install dependencies:
   ```bash
   pnpm install
   # or
   npm install
   ```

## Development

Start the development server:

```bash
pnpm dev
# or
npm run dev
```

The application will be available at `http://localhost:5173`

## Build

Build for production:

```bash
pnpm build
# or
npm run build
```

Preview the production build:

```bash
pnpm preview
# or
npm run preview
```

## Project Structure

```
src/
├── components/
│   └── sidebar.tsx            # Navigation sidebar component
├── pages/
│   ├── _404.tsx              # 404 error page
│   ├── apps/
│   │   ├── index.tsx         # Apps listing page
│   │   └── app/
│   │       └── index.tsx     # Individual app page
│   ├── csc/
│   │   └── index.tsx         # CSC page
│   ├── home/
│   │   ├── index.tsx         # Homepage
│   │   └── style.css         # Home page styles
│   └── rules/
│       └── index.tsx         # YAML rules management page
├── utils/
│   └── backendFetcher.ts     # API utility for backend communication
├── index.tsx                 # Application entry point
└── style.css                 # Global styles
```

## Environment Variables

Copy the `.env.template` file to `.env` and configure the following variables:

```bash
cp .env.template .env
```

**Available variables:**

- `VITE_API_URL`: Backend API URL (default: `http://localhost:8000`)

## Features

- **File Upload**: Drag-and-drop or browse to select multiple YAML files
- **File Management**: Preview, remove, and clear selected files
- **Backend Integration**: Automatically sends files to `/rules/load` endpoint
- **Responsive Design**: Mobile-friendly interface with DaisyUI components
