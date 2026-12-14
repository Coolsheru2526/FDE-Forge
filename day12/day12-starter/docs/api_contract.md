# API contract: Rossmann Store API v1

Team: ________   Reviewed by (other team): ________   Date: ________

An API contract is the promise the API makes to every app that calls it.
If the code changes and the contract does not, a caller breaks.
Fill in every blank from your own running API (the Swagger page at /docs, and scripts/call_api.py).

## Base URL and version
- Base URL on a laptop: ________
- Version (from the Swagger page title): ________

## Authentication
- Header name: ________
- Which endpoints need it: ________
- What you get with no key: status ___ , detail "________"
- What you get with a wrong key: status ___ , detail "________"

## Rate limit
- Calls allowed per key: ___ in ___ seconds
- What you get after that: status ___ , header ________ , detail "________"

## Endpoints

### 1. GET /health
- Needs a key? ___
- Example reply (copy it from your run):
```
```

### 2. GET /store/{store_id}/kpis
- Path and query parameters, their type, limits and defaults:
  - store_id: ________
  - start: ________
  - end: ________
- Example call and reply (store 1, July 2015):
```
```
- Errors (status, when, detail):
  - ___ ________
  - ___ ________
  - ___ ________

### 3. POST /ask
- Request body fields, their type and rules:
  - question: ________
  - store_id: ________
- Example request and reply:
```
```
- Errors (status, when):
  - ___ ________

## Changes
Rule: never rename or remove a field in a reply. Add new fields only. A breaking change needs a new version (/v2/...).

| Date | Change | Breaking? |
|---|---|---|
|  |  |  |
