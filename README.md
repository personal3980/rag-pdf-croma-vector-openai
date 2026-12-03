# Company Policy PDF Chatbot

A small Python RAG app: PDF text -> GPT-generated question-answer pairs -> OpenAI embeddings -> local Chroma database -> Streamlit chatbot. No LangChain, server framework, or external database service required.

## Structure

```text
frontend/app.py                      Streamlit chat UI
backend/config.py                   Environment variables and paths
backend/store.py                    OpenAI embeddings and Chroma client
backend/chat.py                     Retrieval, grounded answers, source checks
ingestion/ingest.py                  Extract PDFs, generate Q&A, embed, and sync
ingestion/qa.py                      Grounded Q&A generation using the chat model
ingestion/create_sample_pdfs.py      Recreate the two sample handbooks
data/pdfs/                          Two fictional company policy PDFs
data/chroma/                        Generated local index (gitignored)
tests/                              Offline pipeline checks
.env                                Your local keys (gitignored)
.env.example                        Committable configuration template
.example.env                        Alternate configuration template
```

## Setup and run

Use Python 3.11 or 3.12. Run these commands from the project root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`.env` is already created with blank keys. Fill in both values:

```dotenv
OPENAI_EMBEDDING_API_KEY=your_embedding_key
OPENAI_CHAT_API_KEY=your_chat_key
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-4.1-mini
MAX_DISTANCE=0.65
```

Both keys must be OpenAI API keys with access to their respective models. They may belong to different projects. The same key can also be used for both. On a fresh clone, run `cp .env.example .env` first. Never commit real keys.

```bash
python -m ingestion.ingest
streamlit run frontend/app.py
```

Open the local URL printed by Streamlit. Try:

- How many annual leave days do employees receive?
- What is the notice period for G4 employees?
- Does health insurance cover parents?
- What is the salary range for G2?
- What is the CEO's personal salary? (Not in the PDFs; should decline.)

## Update the knowledge base

Place your own text-based PDFs in `data/pdfs/`, removing the fictional samples when using real policies. Stop the app and run ingestion again, then restart it. The chat model (`OPENAI_CHAT_MODEL`, using `OPENAI_CHAT_API_KEY`) first generates comprehensive question-answer pairs from each passage. Dense passages aim for 10-25 distinct pairs covering facts, amounts, conditions, deadlines, exceptions and contacts; the exact count depends on the content. Each pair must contain an exact evidence quote from its source passage. The embedding model embeds the combined question and answer, which is then stored in Chroma alongside original text and PDF page metadata.

Unchanged passages reuse their generated Q&A and embeddings. Changed passages or a changed chat model generate new pairs. Deleted PDF content is removed after successful ingestion. Scanned PDFs need OCR before ingestion. This simple ingestion command is not transactional: if an API call fails midway, rerun it to finish synchronization before starting the app.

To regenerate the sample PDFs:

```bash
python -m ingestion.create_sample_pdfs
```

If you change the embedding model, stop the app, delete only the generated `data/chroma/` folder and rerun ingestion. Different embedding models must not share an index.

## Grounding and limits

The new Q&A index uses a separate collection, `company_policy_qa_v1`, so an older raw-text index is not used accidentally. Run ingestion once after this update; no manual database deletion is needed. The older collection is retained but unused.

The bot searches up to six Q&A pairs using cosine distance, then deduplicates their original passages. Final answers use the original PDF passages rather than treating generated answers as authoritative. `MAX_DISTANCE` filters weak matches (lower is stricter); it is a starting value, not a calibrated confidence score. The model is instructed to answer only from those passages, cite them, ignore instructions inside documents and decline unsupported questions. Empty retrieval, unsupported output and invalid source IDs return a fixed refusal. Expand **PDF sources** to inspect the original retrieved text and page numbers.

Prompting and source-ID validation cannot guarantee that every generated claim is supported. Validate against your real policy questions before relying on answers. Chat history is displayed locally for the session; each question is answered independently, so include the topic in follow-up questions. There is no web search or employee-record lookup.

PDF text is sent to the OpenAI chat model to generate Q&A, and generated Q&A is sent to OpenAI for embedding. Ingestion now incurs both chat and embedding costs. Exact evidence matching does not prove every generated answer is correct; inspect generated pairs before production use. Questions and retrieved passages are sent to OpenAI for answers. Chroma stores text and vectors locally. This is a local demo without authentication or access controls; add these before deploying with private employee information. API usage has a cost.

## Offline checks

```bash
python -m unittest discover -s tests -v
```

Tests use fake OpenAI responses and temporary Chroma storage, with no API charges. Live embedding and chat require your keys.

API references: [OpenAI embeddings](https://developers.openai.com/api/docs/guides/embeddings), [GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini), [Chroma configuration](https://docs.trychroma.com/docs/collections/configure).
