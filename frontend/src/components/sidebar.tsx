import { ComponentChildren } from "preact";
import { signal } from "@preact/signals";

interface SidebarProps {
  children?: ComponentChildren;
  className?: string;
  width?: "narrow" | "medium" | "wide";
  position?: "left" | "right";
}

export const isOpen = signal(false);

export function Sidebar({
  children,
  className = "",
  width = "medium",
  position = "left",
}: SidebarProps) {
  const widthClasses = {
    narrow: "w-64",
    medium: "w-80",
    wide: "w-96",
  };

  const positionClasses = {
    left: isOpen.value ? "left-0" : "-left-full lg:left-0",
    right: isOpen.value ? "right-0" : "-right-full lg:right-0",
  };

  return (
    <>
      {isOpen.value && (
        <div
          class="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={() => (isOpen.value = false)}
        />
      )}

      <aside
        class={`fixed top-0 ${positionClasses[position]} h-screen ${widthClasses[width]} 
                bg-base-200 shadow-lg transform transition-transform duration-300 ease-in-out 
                z-50 lg:translate-x-0 ${className}`}
      >
        <div class="flex flex-col h-full">
          <div class="flex items-center justify-between p-4 border-b border-base-300 lg:hidden">
            <h2 class="text-lg font-semibold">Menu</h2>
            <button
              onClick={() => (isOpen.value = false)}
              class="btn btn-ghost btn-sm"
              aria-label="Close sidebar"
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
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>

          <div class="flex-1 overflow-y-auto p-4">{children}</div>
        </div>
      </aside>
    </>
  );
}
