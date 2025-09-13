import backendFetcher from "@/utils/backendFetcher";
import { useEffect, useRef, useState } from "preact/hooks";
import useSWR from "swr";

export default function CscPage() {
  const [losId, setLosId] = useState("");
  const [results, setResults] = useState({});
  const [loading, setLoading] = useState(false);

  const submitBtnRef = useRef<HTMLButtonElement>(null);

  const { data: historyData, mutate: historyMutate } = useSWR(
    `/apps/${losId}/csc_results`,
    backendFetcher
  );

  const historyAriaLabel = `History ${
    Object.keys(results).length > 0 && Object.keys(historyData || {}).length > 0
      ? "(" + Object.keys(historyData).length + ")"
      : ""
  }`;

  useEffect(() => {
    // get query parameter los_id from the url
    // and set it to the losId state
    const params = new URLSearchParams(window.location.search);
    const urlLosId = params.get("los_id");
    if (urlLosId && losId === "") {
      setLosId(urlLosId);
    } else if (urlLosId === null && losId !== "") {
      // set query parameter los_id in the url
      params.set("los_id", losId);
      const newUrl = `${window.location.pathname}?${params.toString()}`;
      window.history.pushState(null, "", newUrl);
    } else if (urlLosId !== null && urlLosId === losId) {
      // click the submit button
      submitBtnRef.current?.click();
    }
  }, [losId, submitBtnRef]);

  const handleSubmit = async (e: Event) => {
    e.preventDefault();
    const form = e.target as HTMLFormElement;
    const losId = (form.elements.namedItem("losId") as HTMLInputElement).value;
    // check if losId is empty or not a number
    if (!losId || isNaN(Number(losId))) {
      alert(`Please enter a valid LOS ID ${losId}`);
      return;
    }
    setLosId(losId);
    try {
      setLoading(true);
      const res = await backendFetcher(`/csc/by_los_id/${losId}`, {
        method: "POST",
      });
      setResults(res);
      historyMutate();
    } catch (error) {
      console.error("Error fetching CSC data:", error);
      alert("An error occurred while fetching CSC data.");
    } finally {
      setLoading(false);
    }
  };
  return (
    <div className="container mx-auto p-6 max-w-6xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Comprehensive Sanity Check</h1>
        <p className="text-base-content/70">
          Perform a comprehensive sanity check (CSC) on an application by LOS ID
        </p>
      </div>
      <form onSubmit={handleSubmit} class="flex items-center gap-4">
        <label htmlFor="losId">LOS ID:</label>
        <input id="losId" type="text" className="input" defaultValue={losId} />
        <button
          type="submit"
          class="btn btn-outline btn-primary"
          ref={submitBtnRef}
        >
          Check{" "}
          {loading && <span class="loading loading-spinner loading-xs"></span>}
        </button>
      </form>
      <div class="tabs tabs-border">
        <input
          type="radio"
          name="my_tabs_2"
          class="tab"
          aria-label="Results"
          defaultChecked
        />
        <div class="tab-content card bg-base-200">
          <div className="card-body">
            {Object.keys(results).length > 0 ? (
              <pre>{JSON.stringify(results, null, 2)}</pre>
            ) : (
              <pre>No results to display.</pre>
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
          <div className="card-body">
            {historyData ? (
              <pre>{JSON.stringify(historyData, null, 2)}</pre>
            ) : (
              <pre>No history to display.</pre>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
