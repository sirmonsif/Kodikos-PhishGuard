# PhishGuard

A  Django + React IDS app
## Backend (Python 3.10+)
```bash
cd backend    
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
python manage.py migrate         # creates tables and seeds trusted domains
python manage.py createsuperuser # login for the dashboard
python manage.py test
python manage.py runserver
```

## Frontend (Node 18+)
```bash
cd frontend
npm install
npm run dev

                   # http://localhost:5173
```

## N8N ()
```bash
website : cybersec.app.n8n.cloud
email :r.benhafri@esi-sba.dz
password: Cybersec28


click on execute each time and the frontend and backend and ngrock always on
```


## Ngrock ()
```bash

i use it to help in the n8n webhooks work

ngrok http 8000


```



## Exemple API 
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





## Job applications
The public page `/apply` (a simulation, no login) collects name, email, phone, position,
description and a CV (5 MB max). Results appear in **Applications**. The CV is flagged if it matches a SHA-256 hash rule or a file header rule,
has a disallowed or mismatched type, a double extension, PDF active content or DOCX macros.
The description is also checked against pattern rules.

Files are kept in `backend/private_uploads/`; only safe ones can be downloaded.
These are static checks, **not an antivirus**: scan files before opening them.




## video demo : 

https://drive.google.com/file/d/188U8uEdsWSoSapr32jfxE3KX7oY1-mjB/view?usp=sharing


## video demo : 

make sure the api key same in n8n and the ngrock same in api call in n8n , also if ther;s problem in ngrock please make sure it's under allowed hosts




