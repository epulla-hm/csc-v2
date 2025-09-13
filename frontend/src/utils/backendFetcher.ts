export const backendFetcher = (url, ...args) =>
  fetch(`${import.meta.env.VITE_API_URL}${url}`, ...args).then((r) => r.json());

export default backendFetcher;
