# PayFlow Intelligence

Ask a question like *"Why did partner payouts fail, and which partners were affected?"* and get an answer built from incident reports and payment records, with the evidence shown next to it.

PayFlow is a made-up payments company. All of the data in this project is synthetic.

## The problem

When payments fail at a fintech company, the facts are spread across different places:

- **Written documents** explain what went wrong: incident reports, runbooks, troubleshooting guides.
- **Structured records** show who was affected: transactions, partners, payment providers, software releases.

Someone on call has to read the documents, find the right incident, then look up the affected transactions and partners by hand. This project does those steps for them.

## How it works, without the jargon

Think of an investigator with two assistants.

1. **The librarian** reads your question and pulls the five most relevant passages from the company's documents. It searches by meaning, so the wording doesn't have to match exactly.
2. **The records clerk** looks up the facts. If your question names something specific, such as payouts, a provider or a service, the clerk pulls every matching incident. If not, the clerk follows the incident numbers the librarian found. Either way you get the release that caused each incident, the transactions that failed, and the partners who were owed money.
3. **The writer** receives both sets of notes and writes the answer. It is told to use only those notes, cite incident numbers, and say what is still unknown.

The writer is an AI language model. Left alone, a model like that can make up convincing details, so here it is handed the facts first and the app shows you the same facts to check.

This approach is called **Graph RAG**. RAG (retrieval-augmented generation) means "look things up before answering". "Graph" means some of the lookup happens in a database that stores connections between things.

## Architecture

```mermaid
flowchart TD
    Q["User asks a question<br/>(Streamlit web app)"] --> V["1. Search documents by meaning<br/>(Chroma)"]
    Q --> P{"2. Does the question name<br/>something specific?"}
    P -->|"Yes, e.g. payouts or Stripe"| G1["Find every matching incident<br/>(Neo4j)"]
    P -->|No| G2["Use the incidents mentioned<br/>in the top 5 passages"]
    V --> G2
    G1 --> F["3. Look up releases, services, partners<br/>and failed transactions (Neo4j)"]
    G2 --> F
    V --> E["4. Combine into one evidence file"]
    F --> E
    E --> L["5. Write an answer from the evidence only<br/>(LLM hosted on Groq)"]
    L --> A["Answer + the evidence behind it"]
```

| Step | What happens | Code |
|---|---|---|
| 1 | Search the documents | `hybrid_retrieval/hybrid_retriever.py` |
| 2 | Spot specific names, IDs and error types in the question | `hybrid_retrieval/question_parser.py` |
| 3 | Query the graph | `graph_retrieval/incident_retriever.py` |
| 4 | Merge both kinds of evidence into text | `hybrid_retrieval/evidence_builder.py` |
| 5 | Send the evidence and rules to the model | `hybrid_retrieval/answer_generator.py` |

### How the records are connected

```mermaid
flowchart LR
    Incident -->|CAUSED_BY_DEPLOYMENT| Deployment
    Incident -->|AFFECTS| Service
    Incident -->|IMPACTS_TRANSACTION| Transaction
    Incident -->|IMPACTS_PARTNER| Partner
    Deployment -->|DEPLOYED_TO| Service
    Transaction -->|BELONGS_TO| Partner
    Transaction -->|ROUTED_TO| PaymentProvider
    Transaction -->|PROCESSED_BY| Service
    Partner -->|USES| PaymentProvider
    Partner -->|PAYOUT_HANDLED_BY| Service
```

A *deployment* is a software release. A *partner* is a business that gets paid through PayFlow. A *payment provider* is a company that moves the money, such as Stripe or Adyen.

## Example

**Question:** Why did partner payouts fail, and which partners were affected?

**Result** (a summary of a real run): 18 failed payouts, traced to 7 incidents.

| Incident | Service | Recorded root cause | Failed payouts |
|---|---|---|---|
| INC-0003 | Refund Service | Authentication or authorization configuration issue | 1 |
| INC-0005 | Refund Service | Database schema or migration issue | 4 |
| INC-0007 | Payment Gateway | Authentication or authorization configuration issue | 3 |
| INC-0014 | Payment Gateway | Application regression from a code change | 1 |
| INC-0024 | Partner Payout | Performance regression | 3 |
| INC-0029 | Partner Payout | Authentication or authorization configuration issue | 3 |
| INC-0049 | Payment Orchestrator | Database schema or migration issue | 3 |

The full answer lists every payout with its partner, provider and amount. It also says what it could not explain: another 306 failed payouts aren't linked to any recorded incident.

## Does it find the right evidence?

The first version only looked up incidents mentioned in the top five passages. For the question above it found 5 of the 18 failed payouts. Searching the graph directly fixed that.

To measure the change, I use 24 questions whose correct incidents are worked out from the raw data files:

| Questions | Correct incidents found, before | After |
|---|---|---|
| 18 that name something specific ("Which payouts through Adyen failed?") | 38% | 100% |
| 6 in everyday words ("Have we had login problems?") | 69% | 69% |

The 100% needs context. These questions were written alongside the feature and use the same names as the data, so it shows the lookup works, not that every real question will succeed. The second row is the honest gap: everyday wording still depends on the top five passages.

The scores cover the search step only, not the wording of the final answer.

## Design decisions

**Why two databases?** Document search is good at "what is this about?" but poor at "list every failed payout linked to this incident". The second question needs exact relationships, which is what a graph database stores.

**Why not let the model query the database itself?** The database queries are written by hand. That makes them predictable and easy to test, at the cost of supporting fewer kinds of questions.

**Why match names in the question with plain text rules?** The names of services, providers and partners are already in the graph, so simple matching is fast, free and gives the same result every time. The cost is that it misses everyday wording.

**Why filter transactions in the database?** An incident can touch payments, refunds and payouts. A database filter is more reliable than asking a model to sort them out.

**How are made-up answers discouraged?** The model's instructions limit it to the supplied evidence, require incident IDs, and require a section on what remains unknown. Its temperature is set to 0 to reduce variation. This lowers the risk but doesn't remove it, which is why the app shows the evidence too.

## The data

| Records | Count |
|---|---|
| Transactions | 10,000 |
| Partners | 100 |
| Deployments | 100 |
| Incidents | 50 |
| Services | 30 |
| Payment providers | 5 |
| Documents | 60 |

The generator scripts use a fixed random seed. `data_generator/validate_data.py` checks that the records agree with each other, for example that every incident points to a real release and that its linked transactions really failed.

## Run it yourself

You need Python 3.12, a [Neo4j](https://neo4j.com/) database (local or cloud) and a [Groq](https://console.groq.com/) API key.

**1. Install**

```bash
git clone https://github.com/vinayakkaladhar/FinTechPaymentIntelligence.git
cd FinTechPaymentIntelligence
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Create a `.env` file** in the project root

```
NEO4J_URI=your-neo4j-uri
NEO4J_USERNAME=your-username
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j
GROQ_API_KEY=your-groq-key
```

**3. Load the graph**, in this order

```bash
python test_neo4j.py                            # check the connection
python -m graph_ingestion.ingest_entities       # services, providers, partners
python -m graph_ingestion.ingest_transactions
python -m graph_ingestion.ingest_deployments
python -m graph_ingestion.ingest_incidents
```

The generated data and the document search index are already in the repository. To rebuild the index, run `python -m vector_ingestion.ingest_documents`.

**4. Start the app**

```bash
python -m streamlit run ui/app.py
```

Open **AI investigation** in the sidebar and ask a question. The other pages show live totals, the evidence behind your last answer, a map of each incident, and the evaluation scores.

To run the example question in the terminal instead:

```bash
python -m hybrid_retrieval.run_graph_rag
```

**5. Run the checks** (optional)

```bash
python -m unittest discover -s tests -t .    # needs no database or API key
python -m evaluation.build_questions         # work out the correct answers
python -m evaluation.run_evaluation          # score the search step
```

## Project layout

```
data_generator/     creates and validates the synthetic data
data/               generated records, documents and search index
graph_ingestion/    loads records into Neo4j
vector_ingestion/   splits documents into passages and indexes them in Chroma
graph_retrieval/    graph queries
hybrid_retrieval/   the main pipeline: search, look up, combine, answer
evaluation/         test questions and scoring
tests/              unit tests
ui/                 Streamlit web app
```

## Known limitations

- **Everyday wording can miss incidents.** "Login problems" isn't recognised as an authentication error, so those questions rely on the top five passages.
- **Written answers aren't scored.** The evaluation checks the evidence, not what the model writes from it.
- **The data is simpler than real life.** Each incident has one recorded cause, and only 7 of the 50 are linked to transactions.

## Next steps

1. Handle everyday wording, for example by matching a question to the closest known root cause.
2. Score the written answers against the evidence.
3. Test with questions written by someone who hasn't seen the data.

## Built with

Python, Neo4j (graph database), Chroma (document search), `all-MiniLM-L6-v2` (turns text into numbers so it can be searched by meaning), LangChain, `gpt-oss-120b` on Groq (writes the answer) and Streamlit (web app).
