"""
Reproducible test harness for the UCG NLP C2025 P01 assignment
---------------------------------------------------------------
Replicates the logic of ChatBot_Historia_Ecuador_MiniGlove_DriveUpload_UCG.ipynb
outside of Google Colab / Gradio and runs the seven documented queries whose
results are reported in entrega/Informe_Chatbot_Embeddings_Jose_Villarreal.docx.

Run:
    python entrega/pruebas_chatbot.py

Dependencies (install if needed):
    pip install numpy pandas scikit-learn openpyxl
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
TAREA = ROOT / "tarea"
VEC_PATH = TAREA / "Embeddings_Historia_Ecuador_placeholder_1024d.vec"
XLSX_PATH = TAREA / "Preguntas_Historia_Ecuador_Varias.xlsx"

SIM_THRESHOLD = 0.4  # same threshold used in the original notebook


def load_embeddings(path: Path) -> tuple[dict[str, np.ndarray], int]:
    """Load a word2vec .vec file into a {word: vector} mapping."""
    emb: dict[str, np.ndarray] = {}
    with path.open(encoding="utf-8") as f:
        header = next(f)
        _n_words, dim = (int(x) for x in header.split())
        for line in f:
            values = line.rstrip().split(" ")
            word = values[0]
            vec = np.asarray(values[1:], dtype="float32")
            emb[word] = vec
    return emb, dim


def tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[¿?¡!\.,;:\"'()]", " ", text)
    return [tok for tok in text.split() if tok]


def build_vectorizer(emb: dict[str, np.ndarray], dim: int):
    def phrase_to_vector(phrase: str) -> np.ndarray:
        tokens = [t for t in tokenize(phrase) if t in emb]
        if not tokens:
            # NOTE: the original notebook returns np.zeros(300) here, which is
            # inconsistent with the 1024-d embeddings. We fix the dimension so
            # cosine_similarity does not raise a shape error for OOV questions.
            return np.zeros(dim, dtype="float32")
        return np.mean([emb[t] for t in tokens], axis=0)
    return phrase_to_vector


def build_answerer(df: pd.DataFrame, vectorizer, threshold: float = SIM_THRESHOLD):
    corpus_vectors = list(df["vector"])

    def answer(question: str):
        v = vectorizer(question)
        if not np.any(v):
            return ("Lo siento, no tengo una respuesta para esa pregunta.", 0.0, None)
        sims = cosine_similarity([v], corpus_vectors)[0]
        idx = int(np.argmax(sims))
        best = float(sims[idx])
        if best < threshold:
            return ("Lo siento, no tengo una respuesta para esa pregunta.", best, idx)
        return (df.iloc[idx]["Respuesta"], best, idx)

    return answer


TEST_PROMPTS = [
    "¿Qué se conmemora el 10 de agosto?",
    "¿Quién construyó el tren en Ecuador?",
    "¿Qué líder liberal impulsó el laicismo en Ecuador?",
    "¿Cuál fue la batalla que selló la independencia ecuatoriana?",
    "Hablame de las islas encantadas del Ecuador",
    "¿Quién fue el presidente asesinado en Quito en 1912?",
    "¿Cuál es la capital de Francia?",
]


def main() -> int:
    if not VEC_PATH.exists() or not XLSX_PATH.exists():
        print(f"[ERROR] Faltan artefactos en {TAREA}.", file=sys.stderr)
        return 1

    print(f"Cargando embeddings desde {VEC_PATH.name} ...")
    emb, dim = load_embeddings(VEC_PATH)
    print(f"  -> {len(emb)} palabras, dim={dim}")

    df = pd.read_excel(XLSX_PATH).dropna().reset_index(drop=True)
    print(f"Corpus cargado: {len(df)} pares Pregunta/Respuesta")

    vectorize = build_vectorizer(emb, dim)
    df["vector"] = df["Pregunta"].apply(vectorize)

    answer = build_answerer(df, vectorize, threshold=SIM_THRESHOLD)

    results = []
    for i, prompt in enumerate(TEST_PROMPTS, 1):
        resp, sim, idx = answer(prompt)
        matched_q = df.iloc[idx]["Pregunta"] if idx is not None else None
        results.append({
            "n": i,
            "prompt": prompt,
            "sim": round(sim, 3),
            "matched_question": matched_q,
            "answer": resp,
        })
        print("\n--- Prueba", i, "-" * 40)
        print(f"Prompt        : {prompt}")
        print(f"Similaridad   : {sim:.3f}  (umbral={SIM_THRESHOLD})")
        print(f"Emparejada con: {matched_q}")
        print(f"Respuesta     : {resp}")

    out = ROOT / "entrega" / "resultados_pruebas.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[OK] Resultados guardados en {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
