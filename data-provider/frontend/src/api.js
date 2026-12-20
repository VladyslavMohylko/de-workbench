// All calls to the REST API are in this file.

const PARTS_URL = "/api/v1/parts";

async function request(url, options) {
  let response;
  try {
    response = await fetch(url, { cache: "no-store", ...options });
  } catch {
    throw new Error("The data provider does not answer. Is it running?");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(errorText(body) ?? `Request failed (${response.status})`);
  return body;
}

// The API explains bad values in "detail": a list of problems, or one text.
function errorText({ detail }) {
  return Array.isArray(detail) ? detail[0].msg.replace("Value error, ", "") : detail;
}

// The same loop every client of this API needs: ask for pages until has_next is false.
async function fetchAllParts() {
  const parts = [];
  let page = 1;
  let answer;
  do {
    answer = await request(`${PARTS_URL}?page=${page}&page_size=50`);
    parts.push(...answer.items);
    page += 1;
  } while (answer.has_next);
  return parts;
}

// Resets the catalog first and reads it only after the reset is finished.
export async function resetAndFetchParts() {
  await request(`${PARTS_URL}/reset`, { method: "POST" });
  return fetchAllParts();
}

export function patchPart(partId, changes) {
  return request(`${PARTS_URL}/${partId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(changes),
  });
}
