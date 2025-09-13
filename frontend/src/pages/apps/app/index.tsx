import backendFetcher from "@/utils/backendFetcher";
import { useEffect } from "preact/hooks";

import useSWR from "swr";

export default function AppPage({ params }: { params: { id: string } }) {
  const { id } = params;

  const { data: lpAppData, mutate: lpAppMutate } = useSWR(
    `/apps/${id}`,
    backendFetcher
  );

  const { data: historyData, isLoading: historyLoading } = useSWR(
    `/apps/${id}/csc_results`,
    backendFetcher
  );

  const { data: generalInfoData, isLoading: generalInfoLoading } = useSWR(
    `/los/${id}/general_info`,
    backendFetcher
  );

  const { data: customFieldsData, isLoading: customFieldsLoading } = useSWR(
    `/los/${id}/custom_fields`,
    backendFetcher
  );

  useEffect(() => {
    lpAppMutate();
  }, [generalInfoData]);

  useEffect(() => {
    document.title = lpAppData
      ? `LOS App ${lpAppData.los_id} - ${lpAppData.payoff_uid}`
      : `LOS App ${id}`;
  }, [lpAppData, id]);

  const historyAriaLabel = `History ${
    Object.keys(historyData || {}).length > 0
      ? "(" + Object.keys(historyData).length + ")"
      : ""
  }`;

  return (
    <div class="space-y-4">
      <h1 class="text-3xl">
        {!lpAppData ? (
          <>
            LOS App <span class="font-bold">{id}</span>
          </>
        ) : (
          <>
            LOS App <span class="font-bold">{lpAppData.los_id}</span> -{" "}
            <span class="font-bold">{lpAppData.payoff_uid}</span>
          </>
        )}
      </h1>
      <div class="tabs tabs-border">
        <input
          type="radio"
          name="my_tabs_2"
          class="tab"
          aria-label="General Info"
          defaultChecked
        />
        <div class="tab-content card bg-base-200">
          <div className="card-body lg:max-w-4xl max-w-sm">
            {!generalInfoLoading && generalInfoData ? (
              <pre class="whitespace-pre-wrap break-words max-w-full">
                {JSON.stringify(generalInfoData, null, 2)}
              </pre>
            ) : (
              <span class="loading loading-spinner loading-xl"></span>
            )}
          </div>
        </div>

        <input
          type="radio"
          name="my_tabs_2"
          class="tab"
          aria-label="Custom Fields"
        />
        <div class="tab-content card bg-base-200">
          <div className="card-body lg:max-w-4xl max-w-sm overflow-auto">
            {!customFieldsLoading && customFieldsData ? (
              <pre class="whitespace-pre-wrap break-words max-w-full">
                {JSON.stringify(customFieldsData, null, 2)}
              </pre>
            ) : (
              <span class="loading loading-spinner loading-xl"></span>
            )}
          </div>
        </div>

        <input
          type="radio"
          name="my_tabs_2"
          class="tab"
          aria-label={historyAriaLabel}
        />
        <div class="tab-content card bg-base-200">
          <div className="card-body lg:max-w-4xl max-w-sm">
            {!historyLoading && historyData ? (
              <pre class="whitespace-pre-wrap break-words max-w-full">
                {JSON.stringify(historyData, null, 2)}
              </pre>
            ) : (
              <span class="loading loading-spinner loading-xl"></span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
