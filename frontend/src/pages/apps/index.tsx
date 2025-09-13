import backendFetcher from "@/utils/backendFetcher";

import useSWR from "swr";

export default function AppsPage() {
  const { data: appsData, isLoading } = useSWR("/apps", backendFetcher);
  return (
    <div className="container mx-auto p-6 max-w-6xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Apps</h1>
        <p className="text-base-content/70">
          See all the apps that have been stored in the CSC system
        </p>
      </div>
      <ul class="list bg-base-100 rounded-box shadow-md">
        <li class="list-row">
          <div class="font-bold">ID</div>
          <div class="font-bold">LOS ID - Payoff UID</div>
          <div class="font-bold">Actions</div>
        </li>
        {!isLoading ? (
          appsData.map((app: any) => (
            <li class="list-row" key={app.id}>
              <div class="flex items-center">{app.id}</div>
              <a
                class="flex items-center hover:underline"
                href={`/apps/${app.los_id}`}
              >
                {app.los_id} - {app.payoff_uid}
              </a>
              <a
                href={`/csc?los_id=${app.los_id}`}
                class="btn btn-outline btn-primary"
              >
                Check
              </a>
              {/* <a
                href={`/apps/${app.los_id}`}
                class="btn btn-outline btn-secondary"
              >
                Info
              </a> */}
            </li>
          ))
        ) : (
          <div class="loading loading-spinner loading-xl"></div>
        )}
      </ul>
    </div>
  );
}
