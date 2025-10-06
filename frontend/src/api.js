export async function searchProfessors(query, topK = 8) {
  const res = await fetch("http://localhost:8000/search", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ query, top_k: topK })
  });
  if (!res.ok) throw new Error(await res.text());
  return await res.json();
}
