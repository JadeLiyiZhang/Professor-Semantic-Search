# Professor Semantic Search (Python + React)

An end-to-end demo for semantic professor search:
- **Backend**: FastAPI + Sentence-Transformers (multilingual), in-memory vectors
- **Frontend**: React (Vite)
- Example queries: `male professor in AI`, `female NLP professor`, `robotics expert`

## Prerequisites
- **macOS**
- **Python 3.10+** (use `python3` on macOS)
- **Node.js 18+**

> The first backend run will download the model `paraphrase-multilingual-MiniLM-L12-v2` (internet required).

## Run the Backend (macOS / Python 3)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```
The API will be available at: `http://localhost:8000`

## Run the Frontend (React + Vite)
Open a new terminal window:
```bash
cd frontend
npm i
npm run dev
```
Open the printed URL (usually `http://localhost:5173`).

## Try Queries
- `male professor in AI`
- `female NLP professor`
- `robotics expert`
- `vector databases`
- `HCI usability`
- `Bayesian time series`

## Replace/Load Data (Ingest)
The backend keeps a simple in-memory dataset. To **replace** it with your own list, POST to `/ingest`.

### Option A: Use a file
1. Save your data as `professors_en.json`:
```json
{
  "professors": [
    {
      "id": "e1",
      "name": "Alan Turner",
      "field": "Computer Science",
      "gender": "male",
      "research_areas": ["Artificial Intelligence", "Deep Learning", "Computer Vision"]
    }
  ]
}
```
2. Send it to the backend:
```bash
curl -X POST http://localhost:8000/ingest   -H "content-type: application/json"   --data-binary @professors_en.json
```

### Option B: One-liner without a file
```bash
curl -X POST http://localhost:8000/ingest   -H "content-type: application/json"   -d '{ "professors": [ { "id": "e1", "name": "Alan Turner", "field": "Computer Science", "gender": "male", "research_areas": ["AI", "CV"] } ] }'
```

> Posting to `/ingest` **replaces** all currently loaded data. If you restart the backend, the built-in 5 demo records are loaded again—just POST again to override.

## Notes
- This demo stores vectors in memory. For production, consider Postgres + **pgvector**, **Faiss**, or **Milvus**.
- You can add authentication, metrics (Prometheus/Grafana), and structured filters (e.g., filter by `gender` then rank by semantic similarity).
- If you see CORS errors when calling from a browser, the backend already enables CORS for local development.
# Professor-Semantic-Search
