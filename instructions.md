# MCP Server Build Instructions (Python 3.14)

## Goal

Build a **secure, modern MCP (Model Context Protocol) server** for FINT API documentation using:

- Python 3.14
- FastAPI with HTTP streaming
- Clean, human-readable naming
- Async-first architecture
- Secure execution model

This MCP server must support FINT / FINTLabs documentation so AI-agents and human users can:

1. Read FINT OAuth2, JSON schema, test client, fint-curl, and federation docs
2. Look up FINT information model domains and resource classes
3. Discover FINT environments (play-with-fint, beta, api) and their endpoints
4. Get JSON Schema URLs for any domain/class combination
5. Search the corpus semantically (vector search)
6. Get step-by-step integration blueprints for consumers (hente data) and providers (levere data/adapter)
7. Generate OpenAPI 3.0 specifications for the FINT API

---

# MCP Tools

## 1. `search_docs`
- Query vector database
- Return top relevant chunks

## 2. `fetch_docs`
- Validate URL (allowlist fintlabs.no / felleskomponent.no / github.com)
- Fetch content using httpx
- Extract readable content (HTML / MD)

## 3. `list_fint_guides`
- List curated FINT how-to topics (OAuth2, JSON schemas, test client, fint-curl, federation, etc.)

## 4. `get_fint_guide`
- Fetch a specific guide by topic (e.g. `oauth2`, `json_schema`, `test_client`, `fint_curl`, `federation`)

## 5. `list_fint_domains`
- List FINT information model domains (administrasjon, utdanning, okonomi, felles) and their resource classes

## 6. `get_fint_schema`
- Get the JSON Schema URL for a domain/class, or list available classes for a domain

## 7. `list_fint_environments`
- List FINT environments (play-with-fint, beta, api) with base URLs and test client links

## 8. `get_fint_endpoints`
- Get canonical FINT API endpoints for an environment

## 9. `get_integration_blueprint`
- One-shot blueprint: requirements, endpoints, code examples, validation checklist, FAQ, related guides

## 10. `get_openapi_spec`
- Generate OpenAPI 3.0.3 specification for the FINT API

---

# Caching

- Versions / endpoints: 1 hour
- Docs: 24 hours
