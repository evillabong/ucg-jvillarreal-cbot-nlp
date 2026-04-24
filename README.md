# ucg-jvillarreal-cbot-nlp

**Universidad Casa Grande — Natural Language Processing (NLP) & LLMs · C2025 P01**

Repositorio del taller *"Configuración de Word Embeddings en un chatbot"*: un
chatbot educativo sobre historia del Ecuador construido sobre embeddings de
palabras preentrenados y similaridad coseno.

- **Autor:** Jose Villarreal Abong
- **Curso:** Maestría — NLP & LLMs, C2025 P01
- **Universidad:** Casa Grande (UCG)
- **Asignación:** [Aula UCG — Moodle, módulo 291498](https://aulaucg.casagrande.edu.ec/mod/assign/view.php?id=291498)

---

## 1. Estructura del repositorio

```
ucg-jvillarreal-cbot-nlp/
├── clase/                               # apuntes y materiales de clase
│   ├── BERT_Topicos_UCG.ipynb
│   ├── Natural Language Processing … en un chatbot _ UCG.mhtml   # consigna
│   ├── Similaridad_coseno_ejemplos_UCG.ipynb
│   ├── Similaridad_TFIDF_Word2Vec_UCG.ipynb
│   ├── Topic_Modelling_UCG.ipynb
│   └── Unidad_02_NLP.pdf
│
├── tarea/                               # artefactos entregados por el docente
│   ├── ChatBot_Historia_Ecuador_MiniGlove_DriveUpload_UCG.ipynb
│   ├── Embeddings_Historia_Ecuador_placeholder_1024d.vec        # 3044 × 1024
│   └── Preguntas_Historia_Ecuador_Varias.xlsx                    # 150 Q/A
│
├── entrega/                             # entregables del estudiante
│   ├── Pruebas_Chatbot_Historia_Ecuador_UCG.ipynb     # ◀ cuaderno con las 7 pruebas
│   ├── Informe_Chatbot_Embeddings_Jose_Villarreal.docx
│   ├── pruebas_chatbot.py
│   └── resultados_pruebas.json
│
└── README.md
```

## 2. Consigna

A partir de un conjunto de preguntas/respuestas temáticas, construir un
chatbot que use embeddings preentrenados para representar semánticamente los
textos y medir similitud, permitiendo encontrar la mejor respuesta. El
entregable es un informe con:

1. Al menos **cinco pruebas documentadas** de interacción: prompt del usuario,
   respuesta del chatbot y comentario sobre si la respuesta fue acertada,
   parcialmente relevante o irrelevante y por qué.
2. Discusión sobre la calidad general, casos de fallo y limitaciones del
   enfoque basado en embeddings tradicionales.
3. Respuesta a la pregunta de cierre: **¿En qué medida los métodos
   tradicionales de NLP basados en embeddings pueden competir con modelos de
   lenguaje modernos como BERT o ChatGPT en tareas de preguntas-respuestas
   especializadas?**

## 3. Arquitectura del chatbot

```
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────────┐
│ Pregunta user   │ ─▶ │ Tokenización +   │ ─▶ │ Promedio de embeddings │
└─────────────────┘    │ filtro OOV       │    │  ∈ R^1024              │
                       └──────────────────┘    └───────────┬────────────┘
                                                           │
                                                           ▼
   ┌──────────────────────┐     ┌─────────────────────────────────────┐
   │ Respuesta del corpus │ ◀── │ argmax(cosine_similarity(v_user,    │
   │ o  "no sé"           │     │         v_pregunta_i))  si ≥ 0.4    │
   └──────────────────────┘     └─────────────────────────────────────┘
```

- **Embeddings:** `Embeddings_Historia_Ecuador_placeholder_1024d.vec` — 3.044
  palabras × 1.024 dimensiones (formato word2vec).
- **Corpus cerrado:** 150 pares `(Pregunta, Respuesta)` del Excel.
- **Métrica:** similaridad coseno (scikit-learn).
- **Umbral de aceptación:** `0.4`; por debajo de ese valor el chatbot responde
  *"Lo siento, no tengo una respuesta para esa pregunta."*

### Diferencias con el notebook original

El notebook `ChatBot_Historia_Ecuador_MiniGlove_DriveUpload_UCG.ipynb` está
pensado para Google Colab (usa `drive.mount` y `files.upload`) y levanta una
UI Gradio. El script `entrega/pruebas_chatbot.py` replica la misma lógica para
ejecución local y corrige dos detalles menores:

1. La dimensión del vector nulo (`np.zeros(300)` → `np.zeros(dim)` con
   `dim = 1024`), que en el notebook original produce un `ValueError` si la
   pregunta no tiene ninguna palabra dentro del vocabulario.
2. Normaliza signos de puntuación en español (`¿`, `?`, `¡`, `!`) antes de
   tokenizar, de modo que "¿tren?" y "tren" produzcan el mismo token.

## 4. Cómo ejecutar

### 4.1 Notebook de pruebas (entregable principal)

El cuaderno `entrega/Pruebas_Chatbot_Historia_Ecuador_UCG.ipynb` contiene las
**siete pruebas documentadas** (mínimo exigido: 5), cada una con su prompt,
similaridad coseno, pregunta del corpus emparejada, respuesta del chatbot y un
comentario sobre la calidad del resultado. Viene con **celdas ya ejecutadas**
para facilitar la revisión, pero es 100 % reproducible:

```bash
pip install numpy pandas scikit-learn openpyxl jupyter
jupyter lab entrega/Pruebas_Chatbot_Historia_Ecuador_UCG.ipynb
# o, sin UI, para re-ejecutar todas las celdas:
jupyter nbconvert --to notebook --execute \
  entrega/Pruebas_Chatbot_Historia_Ecuador_UCG.ipynb --inplace
```

### 4.2 Script CLI (alternativa sin Jupyter)

```bash
pip install numpy pandas scikit-learn openpyxl
python entrega/pruebas_chatbot.py
```

Imprime cada interacción por consola y escribe `entrega/resultados_pruebas.json`.

### 4.3 Notebook original del taller (Google Colab + Gradio)

1. Abrir `tarea/ChatBot_Historia_Ecuador_MiniGlove_DriveUpload_UCG.ipynb` en
   Google Colab.
2. Subir al entorno (o montar desde Drive) los archivos
   `Embeddings_Historia_Ecuador_placeholder_1024d.vec` y
   `Preguntas_Historia_Ecuador_Varias.xlsx` de la carpeta `tarea/`.
3. Ejecutar las 8 celdas en orden. La última levanta una UI Gradio.

## 5. Entregable final

El informe solicitado por la consigna es
[`entrega/Informe_Chatbot_Embeddings_Jose_Villarreal.docx`](entrega/Informe_Chatbot_Embeddings_Jose_Villarreal.docx)
e incluye: introducción, metodología, parámetros de ejecución, **siete
pruebas documentadas** (dos más del mínimo requerido), resumen cuantitativo,
análisis de limitaciones y la respuesta a la pregunta de cierre sobre la
competitividad del enfoque frente a BERT/ChatGPT.

## 6. Resumen rápido de las pruebas

| # | Prompt                                                | sim   | Veredicto                     |
|---|-------------------------------------------------------|-------|-------------------------------|
| 1 | ¿Qué se conmemora el 10 de agosto?                    | 0.817 | Acertada                      |
| 2 | ¿Quién construyó el tren en Ecuador?                  | 0.573 | Acertada (sinonimia)          |
| 3 | ¿Qué líder liberal impulsó el laicismo en Ecuador?    | 0.635 | Acertada por casualidad       |
| 4 | ¿Cuál fue la batalla que selló la independencia …?    | 0.468 | Parcialmente relevante        |
| 5 | Hablame de las islas encantadas del Ecuador           | 0.427 | Irrelevante                   |
| 6 | ¿Quién fue el presidente asesinado en Quito en 1912?  | 0.493 | Irrelevante                   |
| 7 | ¿Cuál es la capital de Francia?                       | 0.528 | Fallo de dominio (no rechaza) |

## 7. Licencia

Uso académico para el curso NLP & LLMs — C2025 P01 de la Universidad Casa
Grande. Los archivos en `tarea/` y `clase/` pertenecen a la cátedra y se
redistribuyen aquí solo para reproducir la entrega.
