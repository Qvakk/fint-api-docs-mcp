# FINT API Docs MCP Server

A secure MCP server for **FINT** (Felles Integrasjons-Tjeneste) — data integration platform for Norwegian municipalities. Built with Python 3.14 and FastAPI.

Provides AI agents and developers with municipal data integration tools:
- FINT domain and resource discovery
- OAuth2 Resource Owner Password flow guidance
- Consumer/Provider adapter blueprints
- JSON schema validation information
- Environment configuration

## Key Features

- OAuth2 Resource Owner Password Credentials flow
- Integration blueprints for consumers/providers
- Domain and resource class discovery
- Vector search through documentation
- Docker containerized deployment
- Prometheus metrics and health checks

## MCP Tools

| Tool | Description |
|------|-------------|
| `search_docs` | Semantic vector search across FINT documentation |
| `fetch_docs` | Fetch documentation from allowed URLs |
| `list_fint_guides` | List all available FINT guides |
| `get_fint_guide` | Fetch a specific FINT guide |
| `list_fint_domains` | List FINT information model domains |
| `get_fint_schema` | Get JSON Schema for a FINT domain/class |
| `list_fint_environments` | List FINT environments |
| `get_fint_endpoints` | Get FINT API endpoints |
| `get_integration_blueprint` | Consumer/Provider integration blueprint |
| `get_openapi_spec` | Generate OpenAPI 3.0.3 specification |

## Quick Start

### Docker (Recommended)

```bash
docker build -t fint-api-docs-mcp .
docker run -d --name fint-api-docs-mcp -p 8014:8000 fint-api-docs-mcp
```

Then ingest documentation into the vector store:

```bash
docker exec fint-api-docs-mcp python scripts/ingest_docs.py
docker restart fint-api-docs-mcp
```

### Docker Compose

```bash
docker-compose up --build
```

### Python

```bash
pip install -r requirements.txt
python scripts/ingest_docs.py
python -m app.main
```

## API Endpoints

### Core

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Server info |
| `GET` | `/health` | Liveness check |
| `GET` | `/health/deep` | Deep health (vector store) |
| `GET` | `/metrics` | Prometheus metrics |
| `GET` | `/docs` | Swagger UI |

### MCP Protocol

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/mcp` | JSON-RPC 2.0 over SSE (MCP streamable HTTP) |
| `POST` | `/mcp-tool` | Legacy custom JSON tool router |

### Documentation

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/search-docs` | Search documentation (vector) |
| `POST` | `/fetch-docs` | Fetch documentation from URL |
| `GET` | `/fint/guides` | List all curated FINT guide topics |
| `POST` | `/fint/guides/get` | Fetch a specific guide by topic |

### FINT Reference

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/fint/domains` | List FINT information model domains |
| `POST` | `/fint/schema` | Get JSON Schema URL for a domain/class |
| `GET` | `/fint/environments` | List FINT environments |
| `POST` | `/fint/endpoints` | Get canonical endpoints for an environment |

### Integration Blueprints & OpenAPI

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/fint/integration-blueprint` | One-shot blueprint for consumer or provider |
| `POST` | `/fint/openapi-spec` | Generate OpenAPI 3.0.3 specification |

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# FINT Kundeportalen client credentials (optional)
FINT_CLIENT_ID=
FINT_CLIENT_SECRET=
FINT_USERNAME=
FINT_PASSWORD=
FINT_SCOPE=fint-client
FINT_ASSET_ID=fintlabs.no

# API settings
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=False

# Auth settings
AUTH_ENABLED=False
API_KEY=your-secret-api-key-here
API_KEY_HEADER=Authorization
API_KEY_SCHEME=Bearer

# Metrics
METRICS_ENABLED=True

# Vector store
VECTOR_DIMENSION=768
VECTOR_STORE_PATH=data/embeddings

# Cache TTLs (seconds)
VERSION_CACHE_TTL=3600
DOCS_CACHE_TTL=86400

# FINT environment: play-with-fint (default) | beta | api
FINT_ENV=play-with-fint
```

## VS Code Integration

Add to `mcp.json`:

```json
"fint-api-docs-mcp": {
  "type": "http",
  "url": "http://localhost:8014/mcp",
  "description": "FINT API Docs MCP — OAuth2, JSON schemas, domains, environments, integration blueprints"
}
```

## Curl Examples

Get the play-with-fint environment endpoints:

```bash
curl -X POST http://localhost:8014/fint/endpoints \
  -H "Content-Type: application/json" \
  -d '{"environment": "play-with-fint"}'
```

Get the integration blueprint for a consumer:

```bash
curl -X POST http://localhost:8014/fint/integration-blueprint \
  -H "Content-Type: application/json" \
  -d '{"client_type": "consumer", "environment": "play-with-fint", "language": "python"}'
```

Get the JSON schema URL for personalressurs:

```bash
curl -X POST http://localhost:8014/fint/schema \
  -H "Content-Type: application/json" \
  -d '{"domain": "administrasjon", "class_name": "personalressurs"}'
```

## Related

- [FINT docs (canonical)](https://www.fintlabs.no)
- [FINT Kundeportalen](https://kunde.felleskomponent.no)
- [FINT JSON Schema Registry](https://schema.fintlabs.no)
- [FINT Play-with-FINT](https://play-with-fint.felleskomponent.no)
- [FINT GitHub](https://github.com/fintlabs)
- ID-porten Docs MCP Server (sibling project in this workspace)
- Terragrunt/Terraform Docs MCP Server (sibling project in this workspace)
