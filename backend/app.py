from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from fastapi.middleware.cors import CORSMiddleware

# ----------------------------
# Model & Storage (in-memory)
# ----------------------------
class Professor(BaseModel):
    id: str
    name: str
    field: str               # e.g., Computer Science
    gender: str              # "male" / "female"
    research_areas: List[str] = Field(default_factory=list)

class IngestRequest(BaseModel):
    professors: List[Professor]

class SearchRequest(BaseModel):
    query: str
    top_k: int = 10

class SearchResult(BaseModel):
    id: str
    name: str
    field: str
    gender: str
    research_areas: List[str]
    score: float

app = FastAPI(title="Professor Semantic Search API")

# Enable CORS for local dev (Vite default port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load multilingual embedding model
# paraphrase-multilingual-MiniLM-L12-v2 supports many languages including Chinese
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
model = SentenceTransformer(MODEL_NAME)

# In-memory "DB"
_PROFS: List[Professor] = []
_VECS: Optional[np.ndarray] = None  # shape: (N, D)

def build_doc(p: Professor) -> str:
    """Build a single text document per professor for semantic search."""
    topics = ", ".join(p.research_areas)
    gender_alias = {
        "男": "male",
        "女": "female",
        "male": "male",
        "female": "female",
    }.get(p.gender, p.gender)
    return f"Name: {p.name}. Gender: {p.gender} {gender_alias}. Field: {p.field}. Research: {topics}."

def recompute_index():
    global _VECS
    if not _PROFS:
        _VECS = None
        return
    docs = [build_doc(p) for p in _PROFS]
    emb = model.encode(docs, normalize_embeddings=True)
    _VECS = np.array(emb, dtype=np.float32)

@app.get("/health")
def health():
    return {"ok": True, "count": len(_PROFS)}

@app.post("/ingest")
def ingest(req: IngestRequest):
    # Replace all for demo simplicity
    global _PROFS
    _PROFS = req.professors
    recompute_index()
    return {"ingested": len(_PROFS)}

@app.post("/search", response_model=List[SearchResult])
def search(req: SearchRequest):
    if not _PROFS or _VECS is None:
        return []

    q = req.query.strip()
    q_vec = model.encode([q], normalize_embeddings=True)

    # cosine similarity since vectors normalized: dot product
    sims = np.dot(_VECS, q_vec[0])  # shape (N,)
    top_k = max(1, min(req.top_k, len(_PROFS)))
    idx = np.argpartition(-sims, top_k - 1)[:top_k]
    # sort final top-k
    idx = idx[np.argsort(-sims[idx])]

    results: List[SearchResult] = []
    for i in idx:
        p = _PROFS[i]
        results.append(SearchResult(
            id=p.id,
            name=p.name,
            field=p.field,
            gender=p.gender,
            research_areas=p.research_areas,
            score=float(sims[i])
        ))
    return results

# ---------- 
# Seed Data
# ----------
@app.on_event("startup")
def seed_data():
    global _PROFS
    if _PROFS:
        return
    demo = [
        Professor(
            id="p1",
            name="Li Wei",
            field="Computer Science",
            gender="Male",
            research_areas=["Artificial Intelligence", "Deep Learning", "Computer Vision"],
        ),
        Professor(
            id="p2",
            name="Wang Mei",
            field="Computer Science",
            gender="Female",
            research_areas=["Natural Language Processing", "Information Retrieval"],
        ),
        Professor(
            id="p3",
            name="John Smith",
            field="Electrical Engineering",
            gender="male",
            research_areas=["Robotics", "Control Systems", "Embedded AI"],
        ),
        Professor(
            id="p4",
            name="Chen Yu",
            field="Data Science",
            gender="Male",
            research_areas=["Machine Learning", "Recommender Systems", "Graph ML"],
        ),
        Professor(
            id="p5",
            name="Zhao Ling",
            field="Artificial Intelligence",
            gender="Female",
            research_areas=["AI Safety", "Causal Inference", "Reinforcement Learning"],
        ),
    ]

    _PROFS = demo
    recompute_index()
