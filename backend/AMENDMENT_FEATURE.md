# Confidentiality Clause Amendments

This feature adds manual and Gemini-assisted drafts to the existing Lexora Sentinel AI backend.

## What it does

- Creates a manual or AI-assisted confidentiality clause amendment.
- Uses the existing Gemini client and approved-playbook Chroma retrieval.
- Stores drafts in SQLite using SQLAlchemy.
- Compares the new clause with the existing confidentiality wording and flags possible duplicate wording or different time periods.
- Requires an explicit submit-for-review action before a reviewer can approve, reject or request changes.
- Generates a new text-based PDF copy only after approval.
- Keeps amendment records and creates cumulative versions: original is version 1; each approved amendment creates the next version.

## Setup

Run from the backend directory:

\`\`\`powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
\`\`\`

Configure the existing backend/.env:

\`\`\`env
REVIEWER_API_TOKEN=your-long-random-token
REVIEWER_ID=authorized-reviewer
LLM_PROVIDER=gemini
LLM_API_KEY=your-gemini-api-key
LLM_MODEL=your-configured-gemini-model
\`\`\`

The API uses the same bearer token as the current Human Review screen. The frontend already reads that token from the Overview workspace.

Start the API from the backend directory:

\`\`\`powershell
uvicorn app.main:app --reload
\`\`\`

Open \`http://127.0.0.1:8000/docs\` and look for **Clause Amendments**.

## Workflow

1. Upload a contract in the existing Contract Analysis workflow.
2. Open **Clause Amendments** in the left navigation.
3. Confirm the Matter ID and Contract ID.
4. Choose Manual clause or AI-assisted draft.
5. Review the draft and validation warnings.
6. Save edits if required.
7. Select Submit for review.
8. An authorized reviewer records APPROVED, REJECTED or CHANGES_REQUESTED.
9. PDF download is enabled only after APPROVED.

## API routes

| Method | Route | Purpose |
|---|---|---|
| POST | \`/amendments/manual\` | Create manual draft |
| POST | \`/amendments/ai\` | Create Gemini draft from approved evidence |
| POST | \`/amendments/compare\` | Compare two clause texts |
| GET | \`/amendments?matter_id=...&contract_id=...\` | List amendments for a contract |
| GET | \`/amendments/{id}\` | Fetch amendment |
| PUT | \`/amendments/{id}\` | Edit draft or changes-requested amendment |
| POST | \`/amendments/{id}/submit-review\` | Move draft to PENDING_REVIEW |
| POST | \`/amendments/{id}/decision\` | Record reviewer decision |
| GET | \`/amendments/{id}/pdf\` | Download approved amended copy |

Every route requires \`Authorization: Bearer <REVIEWER_API_TOKEN>\`.

## AI evidence requirement

AI drafting retrieves the top three approved confidentiality-related chunks using the existing \`retrieve_top_chunks\` function and the existing \`synthetic-demo\` matter scope. If no approved chunks are found, the endpoint returns HTTP 409 with \`INSUFFICIENT EVIDENCE\`; it does not generate an unsupported AI clause.

This implementation assumes the approved playbook has already been indexed in the current Chroma collection. It does not add a new playbook upload or approval screen.

## PDF limitation

The generated PDF is a text-based amendment copy assembled from the extracted contract text plus all approved additional clauses for the same matter and contract. It does not edit the original PDF binary or preserve the original layout, embedded signatures, tables or formatting. The original PDF is not overwritten. Use the original source document and appropriate legal execution process for real agreements.

## Tests

Run from the backend directory:

\`\`\`powershell
python -m pytest tests/test_clause_amendments.py -v
\`\`\`

The tests cover manual draft creation, enforced review submission, approval-gated PDF generation, PDF content, duration conflicts and duplicate language.

## Demo boundary

The existing application uses one configured reviewer bearer token. This first release therefore inherits that single-reviewer authorization model. Before multi-customer production use, add user-level roles and matter ownership checks to every amendment read/write route. Do not use a shared demo token as production identity management.
