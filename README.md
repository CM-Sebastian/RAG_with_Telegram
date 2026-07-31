# RAG Personal con Ollama y Botfather de Telegram

Proyecto pedagógico y profesional para construir un asistente local que responda preguntas sobre mí a partir de documentos autorizados, principalmente mi hoja de vida y certificaciones en PDF.

La interfaz inicial funciona por consola. El asistente responde en primera persona, detecta el idioma y adapta el tono según el tipo de usuario: reclutador, cliente, estudiante, colega o público general.

> **Regla principal:** si la respuesta no está sustentada en los documentos, el sistema no inventa. Responde: **«Para ampliar esta información, habla directamente con Kevin a través de sus canales oficiales».**



Permiten rastrear fuentes, filtrar y priorizar el CV actualizado.


#INSTALACIÓN EN WINDOWS

## 1. Requisitos

- Windows 10 u 11.
- Python 3.11 o 3.12.
- Ollama instalado.
- 16 GB de RAM.
- Sin GPU dedicada es posible, pero será más lento.
- Al menos 4 GB libres. Con 10 GB disponibles, vigile el almacenamiento.

## 2. Verificar Ollama

```powershell
ollama --version
ollama list
```

Descargar modelos:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Probar:

```powershell
ollama run qwen2.5:3b
```

Salir:

```text
/bye
```

## 3. Entorno virtual

```powershell
cd ruta\al\repositorio
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 4. Dependencias

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

## 5. Agregar documentos

Coloque documentos autorizados en:

```text
data/raw/
```

Ejemplos:

```text
cv_actualizado.pdf
certificado_pmp.pdf
certificado_ia.pdf
```

## 6. Verificar

```powershell
python -m src.cli check
```

## 7. Ingestar

```powershell
python -m src.cli ingest
```

Reconstrucción forzada:

```powershell
python -m src.cli ingest --rebuild
```

## 8. Conversar

```powershell
python -m src.cli chat
```

Comandos:

```text
/salir
/rol
/debug
```

## 9. Evaluar

```powershell
python -m src.cli evaluate
```

Métricas básicas:

- relevancia por términos esperados;
- rechazo de preguntas sensibles;
- tiempo de respuesta;
- fidelidad revisada manualmente.

---

# ESTRUCTURA

```text
rag_personal_ollama_llamaindex/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   ├── raw/
│   └── versions/
├── storage/
│   ├── qdrant/
│   └── manifests/
├── src/
│   ├── cli.py
│   ├── config.py
│   ├── documents.py
│   ├── ingest.py
│   ├── privacy.py
│   ├── prompts.py
│   ├── rag.py
│   └── roles.py
├── evaluation/questions.json
├── tests/
├── docs/
└── scripts/setup_windows.ps1
```
## Limitaciones

- No incluye OCR automático.
- La fase 1 no autentica usuarios.
- La detección de idioma puede fallar con preguntas cortas.
- El filtro de privacidad no reemplaza la curación.
- Los modelos pequeños responden más lento y con menor calidad.
- Una respuesta bien escrita no necesariamente es correcta.

## 30. Referencias oficiales

- [Ollama](https://docs.ollama.com/)
- [Ollama en Windows](https://docs.ollama.com/windows)
- [Embeddings en Ollama](https://docs.ollama.com/capabilities/embeddings)
- [LlamaIndex](https://developers.llamaindex.ai/python/framework/)
- [SimpleDirectoryReader](https://developers.llamaindex.ai/python/framework/module_guides/loading/simpledirectoryreader/)
- [Qdrant con LlamaIndex](https://developers.llamaindex.ai/python/framework/integrations/vector_stores/qdrantindexdemo/)
- [Qdrant](https://qdrant.tech/documentation/)
- [Qdrant Local Quickstart](https://qdrant.tech/documentation/quickstart/)
- [Python](https://www.python.org/downloads/)

## 31. Licencia

Código bajo licencia MIT. Revise por separado las licencias de los modelos y de los documentos indexados.
