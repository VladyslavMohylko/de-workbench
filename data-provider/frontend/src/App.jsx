import { useEffect, useMemo, useRef, useState } from "react";
import { patchPart, resetAndFetchParts } from "./api.js";
import PartsTable from "./PartsTable.jsx";

const PAGE_SIZES = [10, 20, 50];

// Opening the page resets the catalog exactly once. The promise lives outside the component
// because React StrictMode runs effects twice during development.
let firstLoad = null;

export default function App() {
  const [parts, setParts] = useState(null); // null = not loaded yet
  const [choices, setChoices] = useState({});
  const [resetCount, setResetCount] = useState(0);
  const [resetting, setResetting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(PAGE_SIZES[0]);

  // The newest data, readable at any moment by the queued changes below.
  const latestParts = useRef([]);
  const queue = useRef(Promise.resolve());

  function showParts(newParts) {
    latestParts.current = newParts;
    setParts(newParts);
  }

  function showDefaults(defaultParts) {
    showParts(defaultParts);
    setChoices(collectChoices(defaultParts));
    setResetCount((count) => count + 1);
    setError("");
  }

  // Changes run one after another, so a reset can never overtake a save that started before it.
  function inOrder(action) {
    const result = queue.current.then(action);
    queue.current = result.catch(() => {});
    return result;
  }

  useEffect(() => {
    firstLoad ??= resetAndFetchParts();
    firstLoad.then(showDefaults, (problem) => setError(problem.message));
  }, []);

  async function handleReset() {
    setResetting(true);
    try {
      showDefaults(await inOrder(resetAndFetchParts));
      setMessage("Default catalog restored.");
    } catch (problem) {
      setError(problem.message);
    }
    setResetting(false);
  }

  // buildChanges gets the newest version of the part and returns the fields to change.
  function savePart(partId, buildChanges) {
    return inOrder(async () => {
      const part = latestParts.current.find((item) => item.part_id === partId);
      const saved = await patchPart(partId, buildChanges(part));
      showParts(latestParts.current.map((item) => (item.part_id === partId ? saved : item)));
      setMessage(`Part ${partId} saved.`);
    });
  }

  const found = useMemo(() => findParts(parts ?? [], search), [parts, search]);
  const pageCount = Math.max(1, Math.ceil(found.length / pageSize));
  const currentPage = Math.min(page, pageCount);
  const start = (currentPage - 1) * pageSize;
  const visible = found.slice(start, start + pageSize);
  const apiUrl = `${window.location.origin}/api/v1/parts?page=1&page_size=10`;

  return (
    <>
      <header className="top">
        <div>
          <h1>Car parts catalog</h1>
          <p>Sample data provider. Reloading this page restores the default catalog.</p>
        </div>
        <a className="docs-link" href="/docs" target="_blank" rel="noreferrer">
          API documentation (OpenAPI)
        </a>
      </header>

      <main>
        <p className="api-hint">
          <span>This table as data:</span>
          <a href={apiUrl} target="_blank" rel="noreferrer">
            <code>GET {apiUrl}</code>
          </a>
          <span>
            From Zeppelin, use <code>http://data-provider:8000</code> instead of <code>{window.location.origin}</code>.
          </span>
        </p>

        <div className="toolbar">
          <label className="search">
            Search
            <input
              type="search"
              value={search}
              placeholder="Name, SKU, manufacturer, car model…"
              onChange={(event) => {
                setSearch(event.target.value);
                setPage(1);
              }}
            />
          </label>
          <span className="message" role="status">
            {message}
          </span>
          <button type="button" className="button" onClick={handleReset} disabled={resetting}>
            {resetting ? "Resetting…" : "Reset to defaults"}
          </button>
        </div>

        {error && (
          <p className="page-error" role="alert">
            {error} <button type="button" className="button" onClick={handleReset}>Try again</button>
          </p>
        )}

        {parts === null ? (
          !error && <p className="empty">Loading the catalog…</p>
        ) : (
          <>
            <p className="edit-hint">
              Click a value to change it. <kbd>Enter</kbd> saves, <kbd>Esc</kbd> cancels. The button in the
              “Fits” column shows the compatible vehicles and more details.
            </p>
            {/* A new key after each reset closes open editors and expanded rows. */}
            <PartsTable key={resetCount} parts={visible} choices={choices} onSave={savePart} />
            {found.length === 0 && <p className="empty">No part matches “{search}”.</p>}

            <nav className="pages" aria-label="Pages">
              <span>
                {found.length === 0 ? "0 parts" : `${start + 1}–${start + visible.length} of ${found.length} parts`}
                {found.length !== parts.length && ` (${parts.length} in total)`}
              </span>
              <div className="page-buttons">
                <button type="button" disabled={currentPage === 1} onClick={() => setPage(currentPage - 1)}>
                  Previous
                </button>
                {Array.from({ length: pageCount }, (_, index) => index + 1).map((number) => (
                  <button
                    key={number}
                    type="button"
                    aria-label={`Page ${number}`}
                    aria-current={number === currentPage ? "page" : undefined}
                    onClick={() => setPage(number)}
                  >
                    {number}
                  </button>
                ))}
                <button type="button" disabled={currentPage === pageCount} onClick={() => setPage(currentPage + 1)}>
                  Next
                </button>
              </div>
              <label>
                Rows per page{" "}
                <select
                  value={pageSize}
                  onChange={(event) => {
                    setPageSize(Number(event.target.value));
                    setPage(1);
                  }}
                >
                  {PAGE_SIZES.map((size) => (
                    <option key={size}>{size}</option>
                  ))}
                </select>
              </label>
            </nav>
          </>
        )}
      </main>
    </>
  );
}

// Every word of the search text must appear somewhere in the part.
function findParts(parts, search) {
  const words = search.toLowerCase().split(/\s+/).filter(Boolean);
  if (words.length === 0) return parts;
  return parts.filter((part) => {
    const text = [
      part.part_id,
      part.name,
      part.sku,
      part.oem_number,
      part.category.name,
      part.category.parent_name,
      part.manufacturer.name,
      part.country_of_production.name,
      part.supplier.name,
      part.warehouse.city,
      part.condition,
      ...part.tags,
      ...part.compatibility.flatMap((vehicle) => [vehicle.vendor, vehicle.model, vehicle.year_of_production]),
    ]
      .join(" ")
      .toLowerCase();
    return words.every((word) => text.includes(word));
  });
}

// The different categories, manufacturers, vehicles... of the default catalog, for the drop-down lists.
function collectChoices(parts) {
  const unique = (items) => [...new Map(items.map((item) => [JSON.stringify(item), item])).values()];
  const of = (field) => unique(parts.map((part) => part[field]));
  return {
    category: of("category"),
    manufacturer: of("manufacturer"),
    country_of_production: of("country_of_production"),
    currency: of("currency"),
    warehouse: of("warehouse"),
    supplier: of("supplier"),
    vehicles: unique(parts.flatMap((part) => part.compatibility)),
  };
}
