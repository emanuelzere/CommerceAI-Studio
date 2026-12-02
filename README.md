# CommerceAI Studio v4.0
Multi-industry market basket analysis prototype. Python 3.10+; no third-party dependencies.

## Run
Open this folder in VS Code. `python3 app.py` (macOS) or `python app.py` (Windows). Open http://127.0.0.1:8000. Select a business in the sidebar. Each sector has its own SQLite database and saved thresholds. First launch imports its synthetic sample; custom starts with a fashion sample, which you can replace. Import CSV affects only the selected business; reset restores its bundled sample. Do not copy an old SQLite file over these databases. To migrate old data, import the original CSV into the desired workspace.

## CSV
`order_id,product,quantity,kind,category`. Tech recommends only `accessory`; mark primary devices `device`. Other sectors use `product` and permit statistically associated products regardless of kind. Category is optional. No technical compatibility guarantee. Synthetic examples are intentionally correlated, not real sales.

## Architecture
`datasets/` → parser → workspace SQLite → Apriori/Eclat → association rules → ranking (confidence × lift) → REST API → dashboard/store. Technical metrics are displayed in Analiza AI, not in store cards. Association rules up to 3 items; top 8 single-product recommendations; analysis table shows first 100 rules. No prices or actual checkout.

## API
GET /api/state; GET /health; POST /api/business {business}; POST /api/import (raw CSV); POST /api/train {support,confidence,lift}; POST /api/recommend {cart:[IDs]}; POST /api/category {id,kind}; POST /api/demo. Optional X-Workspace header guards stale writes. Server binds localhost. Active workspace is global to the local server, not multi-user isolation; no authentication. Do not expose publicly.

## Tests and GitHub
`python3 -m unittest discover -s tests`. Synthetic datasets are tracked; private CSVs outside datasets/ and workspace DBs are ignored. `git init`, `git add .`, `git commit -m "CommerceAI v4 multi-industry"`, `git branch -M main`, `git remote add origin YOUR_URL`, `git push -u origin main`.
