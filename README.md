# PhishGuard

Small Django + React app that flags emails sent from look-alike domains.

## Backend (Python 3.10+)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
# edit .env: set DJANGO_SECRET_KEY and API_KEY
python manage.py migrate         # creates tables and seeds trusted domains
python manage.py createsuperuser # login for the dashboard
python manage.py test
python manage.py runserver
```

## Frontend (Node 18+)
```bash
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

## API
```bash
curl -X POST http://127.0.0.1:8000/api/analyze/ \
  -H "Content-Type: application/json" -H "X-API-Key: change-me" \
  -d '{"subject":"Verify","body":"Click here","address":"security@paypa1.com"}'
```
Response:
```json
{"verdict":"alert","domain":"paypa1.com","closest_domain":"paypal.com","score":1.0,"threshold":0.65}
```

## Pattern rules
In **Rules**, add words, phrases or regular expressions. They are checked against the subject
and body (case-insensitive). Any active match turns the verdict into `alert`; the response
lists `matched_rules` and `reasons`.

## n8n
1. Import `n8n/phisherguard_workflow.json`.
2. Add your IMAP credentials to **Email Trigger**.
3. In **Analyze**, set the same API key as in `.env`.
4. Replace the **Alert** and **Safe** nodes with your actions.

If n8n runs in Docker, use `http://host.docker.internal:8000/api/analyze/` and run
`python manage.py runserver 0.0.0.0:8000` (on Linux, also start the container with
`--add-host=host.docker.internal:host-gateway`). n8n Cloud cannot reach your localhost.

## Optional BERT scorer
`pip install -r requirements-bert.txt`, then set `USE_BERT=true`. An email is flagged if
either scorer passes its threshold. `BERT_THRESHOLD=0.95` is a placeholder, **not calibrated**:
run your evaluation script and put the best value in `.env`.

## Limitations
- Subject and body are only checked against your pattern rules; broad rules cause false alerts.
- A domain that is not similar to any trusted one is "safe", even if it is malicious
  (for example `paypal.com.evil.net` is read as `evil.net`).
- Similar legitimate domains can raise false alerts: add them to the trusted list.
- The sender address can be spoofed; an exact match is not proof (check SPF/DKIM/DMARC).
- Two-level suffixes use a short built-in list.
- For production: set `DJANGO_DEBUG=false`, use HTTPS and a real web server.

## Job applications
The public page `/apply` (a simulation, no login) collects name, email, phone, position,
description and a CV (5 MB max). Results appear in **Applications**. The CV is flagged if it matches a SHA-256 hash rule or a file header rule,
has a disallowed or mismatched type, a double extension, PDF active content or DOCX macros.
The description is also checked against pattern rules.

Files are kept in `backend/private_uploads/`; only safe ones can be downloaded.
These are static checks, **not an antivirus**: scan files before opening them.

n8n can submit too: `POST /api/applications/` as multipart form data with the `X-API-Key`
header and fields `full_name`, `email`, `phone`, `position`, `description`, `cv`.
