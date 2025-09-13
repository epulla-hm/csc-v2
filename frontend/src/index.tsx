import { render } from "preact";
import {
  LocationProvider,
  Router,
  Route,
  lazy,
  ErrorBoundary,
} from "preact-iso";

import { Sidebar, isOpen } from "@/components/sidebar";

import "@/style.css";

// sync
import HomePage from "@/pages/home";
import NotFound from "@/pages/_404";

// async (lazy)
const CscPage = lazy(() => import("@/pages/csc"));
const AppsPage = lazy(() => import("@/pages/apps"));
const RulesPage = lazy(() => import("@/pages/rules"));

export function App() {
  return (
    <LocationProvider>
      <div class="flex">
        <Sidebar>
          <nav class="space-y-2">
            <a href="/" class="block p-2 rounded hover:bg-base-300">
              Home
            </a>
            <a href="/csc" class="block p-2 rounded hover:bg-base-300">
              CSC
            </a>
            <a href="/apps" class="block p-2 rounded hover:bg-base-300">
              Apps
            </a>
            <a href="/rules" class="block p-2 rounded hover:bg-base-300">
              Rules
            </a>
          </nav>
        </Sidebar>

        <div class="flex-1 lg:ml-80">
          <div class="lg:hidden p-4 border-b border-base-300">
            <button
              onClick={() => (isOpen.value = true)}
              class="btn btn-ghost btn-sm"
              aria-label="Open sidebar"
            >
              <svg
                class="w-6 h-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M4 6h16M4 12h16M4 18h16"
                />
              </svg>
            </button>
          </div>
          <main class="p-4">
            <ErrorBoundary>
              <Router>
                <Route path="/" component={HomePage} />
                <Route path="/csc" component={CscPage} />
                <Route path="/apps" component={AppsPage} />
                <Route path="/apps/*" component={Apps} />
                <Route path="/rules" component={RulesPage} />
                <Route default component={NotFound} />
              </Router>
            </ErrorBoundary>
          </main>
        </div>
      </div>
    </LocationProvider>
  );
}

const AppPage = lazy(() => import("@/pages/apps/app"));

function Apps() {
  return (
    <Router>
      <></>
      <Route path="/:id" component={AppPage} />
    </Router>
  );
}

render(<App />, document.getElementById("app"));
