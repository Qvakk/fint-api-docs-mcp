"""
Integration blueprint tool for FINT — the "one-stop" tool for AI-agents and humans.

Returns everything needed to integrate with FINT as a consumer (hente data)
or provider (levere data / adapter).
"""
from typing import Dict, Any, List
from app.services.fint_service import FINT_ENVIRONMENTS
from app.tools.fint_guides import FINT_GUIDES


def _endpoints_for(env: str) -> Dict[str, str]:
    info = FINT_ENVIRONMENTS.get(env, FINT_ENVIRONMENTS["play-with-fint"])
    return {
        "base_url": info["base_url"],
        "test_client": info["test_client"],
        "idp_token_url": "https://idp.felleskomponent.no/nidp/oauth/nam/token",
        "schema_registry": "https://schema.fintlabs.no",
        "kundeportalen": "https://kunde.felleskomponent.no",
        "token_generator": "https://token.fintlabs.no",
        "role_catalog": "https://role-catalog.vigoiks.no",
    }


def _requirements_consumer() -> List[Dict[str, str]]:
    return [
        {"property": "Kundeportalen account", "value": "Register at https://kunde.felleskomponent.no to get client credentials.", "rationale": "All FINT API access requires OAuth2 client credentials from Kundeportalen."},
        {"property": "client_id + client_secret", "value": "Obtained from Kundeportalen. Used for HTTP Basic Auth at the token endpoint.", "rationale": "FINT uses OAuth2 Resource Owner Password Credentials grant."},
        {"property": "username + password", "value": "Service account credentials from Kundeportalen.", "rationale": "The password grant requires a username/password in addition to client credentials."},
        {"property": "scope", "value": "fint-client (default). May vary per organisation.", "rationale": "Defines which resources the token grants access to."},
        {"property": "assetId (x-org-id header)", "value": "Your organisation's domain (e.g. 'fintlabs.no'). Sent as x-org-id header.", "rationale": "Identifies which organisation's data you are requesting."},
        {"property": "x-client header", "value": "Your client username. Sent as x-client header.", "rationale": "Used for audit and access control."},
        {"property": "Token endpoint", "value": "POST https://idp.felleskomponent.no/nidp/oauth/nam/token with grant_type=password", "rationale": "FINT uses the OAuth2 Resource Owner Password Credentials flow exclusively."},
        {"property": "Token caching", "value": "Cache the access_token for ~3500 seconds (just under 1 hour).", "rationale": "The fint-curl script uses a 3500-second TTL. Re-fetch before expiry."},
        {"property": "Accept header", "value": "application/json;charset=UTF-8", "rationale": "FINT returns HAL+JSON (Hypertext Application Language)."},
        {"property": "Pagination", "value": "FINT uses HAL _links for pagination. Follow 'next', 'prev', 'first', 'last' links.", "rationale": "Large result sets are paginated. Use the HAL links to traverse."},
    ]


def _requirements_provider() -> List[Dict[str, str]]:
    return [
        {"property": "Adapter development", "value": "Build an adapter that pushes data from your fagsystem into FINT.", "rationale": "Providers supply data to FINT; consumers read it."},
        {"property": "Information model", "value": "Your adapter must map your fagsystem's data model to FINT's information model classes.", "rationale": "FINT normalises all data through its information model."},
        {"property": "JSON Schema compliance", "value": "All data pushed to FINT must validate against the JSON Schema for the target class at https://schema.fintlabs.no.", "rationale": "FINT validates all incoming data against its JSON schemas (draft-07)."},
        {"property": "OAuth2 credentials", "value": "Same as consumer — client_id, client_secret, username, password from Kundeportalen.", "rationale": "Adapters also authenticate via OAuth2 password grant."},
        {"property": "x-org-id header", "value": "Your organisation's domain.", "rationale": "Identifies which organisation owns the data."},
        {"property": "Adapter registration", "value": "Contact FINT (Novari IKS) to register your adapter and get the necessary scopes.", "rationale": "Adapters must be registered before they can push data."},
    ]


def _validation_consumer() -> List[Dict[str, str]]:
    return [
        {"check": "Token is cached and reused until near expiry", "how": "Store the access_token with its expires_in. Re-fetch when < 60 seconds remain.", "severity": "error"},
        {"check": "x-org-id header matches your assetId from Kundeportalen", "how": "Compare the header value with the assetId field in your client.json.", "severity": "error"},
        {"check": "x-client header is set to your username", "how": "Send x-client: <username> on every request.", "severity": "error"},
        {"check": "Accept header is application/json;charset=UTF-8", "how": "FINT returns HAL+JSON. Without this header you may get unexpected responses.", "severity": "warning"},
        {"check": "Handle HAL pagination (_links.next)", "how": "Check for _links.next in the response. Follow it to get the next page.", "severity": "warning"},
        {"check": "Use the test-client first to explore data", "how": f"Open {FINT_ENVIRONMENTS['play-with-fint']['test_client']} and browse the API interactively.", "severity": "info"},
        {"check": "Validate JSON responses against schemas", "how": "Use jsonvalidate or jsonschema library against https://schema.fintlabs.no.", "severity": "info"},
    ]


def _validation_provider() -> List[Dict[str, str]]:
    return [
        {"check": "All outgoing data validates against the target JSON schema", "how": "Run jsonvalidate (or equivalent) against https://schema.fintlabs.no/<domain>/<class>.json before pushing.", "severity": "error"},
        {"check": "Adapter is registered with FINT (Novari IKS)", "how": "Contact FINT to register your adapter and get the required scopes.", "severity": "error"},
        {"check": "Data model mapping is complete and tested", "how": "Map every required field from your fagsystem to the FINT information model class.", "severity": "error"},
        {"check": "Use the beta environment for integration testing", "how": "Push to https://beta.felleskomponent.no before going to production.", "severity": "warning"},
    ]


def _faq_consumer() -> List[Dict[str, str]]:
    return [
        {"q": "What OAuth2 flow does FINT use?", "a": "Resource Owner Password Credentials (grant_type=password). You need client_id, client_secret, username, and password from Kundeportalen."},
        {"q": "Where do I get credentials?", "a": "https://kunde.felleskomponent.no — log in and copy your client details into a client.json file."},
        {"q": "How long is the access_token valid?", "a": "Typically ~3600 seconds (1 hour). The fint-curl script caches for 3500 seconds to be safe."},
        {"q": "What format does FINT return?", "a": "HAL+JSON (Hypertext Application Language). Resources are in _embedded._entries, links in _links."},
        {"q": "How do I paginate through results?", "a": "Follow the _links.next, _links.prev, _links.first, _links.last URLs in the HAL response."},
        {"q": "Can I try FINT without credentials?", "a": "Yes — use the Play-with-FINT environment at https://play-with-fint.felleskomponent.no/test-client/. No auth required."},
        {"q": "What is the x-org-id header?", "a": "Your organisation's domain (assetId from Kundeportalen). It tells FINT which organisation's data you want."},
    ]


def _faq_provider() -> List[Dict[str, str]]:
    return [
        {"q": "What is an adapter?", "a": "A piece of software that reads data from your fagsystem and pushes it into FINT, mapped to FINT's information model."},
        {"q": "How do I register my adapter?", "a": "Contact Novari IKS (FINT's operator). They will register your adapter and assign the necessary scopes."},
        {"q": "Do I need to validate my data before pushing?", "a": "Yes — FINT validates all incoming data against its JSON schemas. Use jsonvalidate or the jsonschema library."},
        {"q": "Where are the JSON schemas?", "a": "https://schema.fintlabs.no/<domain>/<class>.json — e.g. https://schema.fintlabs.no/administrasjon/personalressurs.json"},
    ]


def _related_consumer() -> List[Dict[str, str]]:
    return [
        {"topic": "oauth2", "title": FINT_GUIDES["oauth2"]["title"]},
        {"topic": "fint_curl", "title": FINT_GUIDES["fint_curl"]["title"]},
        {"topic": "test_client", "title": FINT_GUIDES["test_client"]["title"]},
        {"topic": "json_schema", "title": FINT_GUIDES["json_schema"]["title"]},
        {"topic": "integrate_index", "title": FINT_GUIDES["integrate_index"]["title"]},
    ]


def _related_provider() -> List[Dict[str, str]]:
    return [
        {"topic": "integrate_index", "title": FINT_GUIDES["integrate_index"]["title"]},
        {"topic": "json_schema", "title": FINT_GUIDES["json_schema"]["title"]},
        {"topic": "information_model", "title": FINT_GUIDES["information_model"]["title"]},
        {"topic": "technical_index", "title": FINT_GUIDES["technical_index"]["title"]},
    ]


def _python_consumer(endpoints: Dict[str, str]) -> str:
    return f'''# FINT API consumer — fetch data with OAuth2 password grant
# Requires: pip install requests
import requests, time

CLIENT_ID = "$CLIENT_ID"          # from Kundeportalen
CLIENT_SECRET = "$CLIENT_SECRET"  # from Kundeportalen
USERNAME = "$USERNAME"            # from Kundeportalen
PASSWORD = "$PASSWORD"            # from Kundeportalen
SCOPE = "fint-client"
ASSET_ID = "fintlabs.no"          # your org domain
TOKEN_URL = "{endpoints['idp_token_url']}"
API_BASE = "{endpoints['base_url']}"

_token = None
_token_expiry = 0

def get_token():
    global _token, _token_expiry
    if _token and time.time() < _token_expiry - 60:
        return _token
    resp = requests.post(TOKEN_URL,
        auth=(CLIENT_ID, CLIENT_SECRET),
        data={{"grant_type": "password", "username": USERNAME, "password": PASSWORD, "scope": SCOPE}},
        timeout=10)
    resp.raise_for_status()
    data = resp.json()
    _token = data["access_token"]
    _token_expiry = time.time() + data.get("expires_in", 3600)
    return _token

def fetch_resource(path: str):
    headers = {{
        "Authorization": f"Bearer {{get_token()}}",
        "Accept": "application/json;charset=UTF-8",
        "x-org-id": ASSET_ID,
        "x-client": USERNAME,
    }}
    return requests.get(f"{{API_BASE}}{{path}}", headers=headers, timeout=30).json()

# Example: fetch organisation elements
data = fetch_resource("/administrasjon/organisasjon/organisasjonselement")
for entry in data.get("_embedded", {{}}).get("_entries", []):
    print(entry.get("navn"), entry.get("organisasjonsnummer"))
'''


def _curl_consumer(endpoints: Dict[str, str]) -> str:
    return f'''# FINT API consumer — curl example
# 1) Get an access token
TOKEN=$(curl -s "{endpoints['idp_token_url']}" \\
  -u "$CLIENT_ID:$CLIENT_SECRET" \\
  -d grant_type=password \\
  -d username="$USERNAME" \\
  -d password="$PASSWORD" \\
  -d scope="fint-client" | jq -r '.access_token')

# 2) Fetch a resource
curl -H "Authorization: Bearer $TOKEN" \\
  -H "Accept: application/json;charset=UTF-8" \\
  -H "x-org-id: fintlabs.no" \\
  -H "x-client: $USERNAME" \\
  "{endpoints['base_url']}/administrasjon/organisasjon/organisasjonselement" | jq .
'''


def _bash_fint_curl(endpoints: Dict[str, str]) -> str:
    return f'''# fint-curl — the official FINT CLI tool
# Save your Kundeportalen credentials as client.json:
# {{"clientId":"...","openIdSecret":"...","username":"...","password":"...","scope":"fint-client","idpUri":"{endpoints['idp_token_url']}","assetId":"fintlabs.no"}}

# Then run:
# ./fint-curl {endpoints['base_url']}/administrasjon/organisasjon/organisasjonselement

# The script auto-caches the token for 3500 seconds.
# Full script: https://www.fintlabs.no/#/technical/fintcurl
'''


def _python_provider(endpoints: Dict[str, str]) -> str:
    return f'''# FINT adapter — validate and push data
# Requires: pip install requests jsonschema
import requests, json, jsonschema

CLIENT_ID = "$CLIENT_ID"
CLIENT_SECRET = "$CLIENT_SECRET"
USERNAME = "$USERNAME"
PASSWORD = "$PASSWORD"
TOKEN_URL = "{endpoints['idp_token_url']}"
API_BASE = "{endpoints['base_url']}"
SCHEMA_URL = "{endpoints['schema_registry']}"

def get_token():
    resp = requests.post(TOKEN_URL,
        auth=(CLIENT_ID, CLIENT_SECRET),
        data={{"grant_type": "password", "username": USERNAME, "password": PASSWORD, "scope": "fint-client"}},
        timeout=10)
    resp.raise_for_status()
    return resp.json()["access_token"]

def validate_against_schema(data: dict, domain: str, class_name: str):
    schema_resp = requests.get(f"{{SCHEMA_URL}}/{{domain}}/{{class_name}}.json", timeout=10)
    schema = schema_resp.json()
    jsonschema.validate(data, schema, cls=jsonschema.Draft7Validator)

def push_resource(path: str, data: dict):
    token = get_token()
    headers = {{
        "Authorization": f"Bearer {{token}}",
        "Accept": "application/json;charset=UTF-8",
        "Content-Type": "application/json",
        "x-org-id": "fintlabs.no",
        "x-client": USERNAME,
    }}
    return requests.put(f"{{API_BASE}}{{path}}", headers=headers, json=data, timeout=30)

# Example: validate and push a personalressurs
# validate_against_schema(personalressurs_data, "administrasjon", "personalressurs")
# push_resource("/administrasjon/personal/personalressurs/ansattnummer/12345", personalressurs_data)
'''


def get_blueprint(client_type: str, environment: str = "play-with-fint", language: str = "python") -> Dict[str, Any]:
    env = (environment or "play-with-fint").lower().strip()
    if env not in FINT_ENVIRONMENTS:
        raise ValueError(f"Unknown environment: '{environment}'. Use one of: play-with-fint, beta, api.")

    if client_type not in ("consumer", "provider"):
        raise ValueError(f"Unknown client_type: '{client_type}'. Use 'consumer' (hente data) or 'provider' (levere data/adapter).")

    endpoints = _endpoints_for(env)

    if client_type == "consumer":
        title = "Consumer — hente data fra FINT"
        requirements = _requirements_consumer()
        validation = _validation_consumer()
        faq = _faq_consumer()
        related = _related_consumer()
        code_examples = []
        if language in ("python", "py"):
            code_examples.append({"language": "python", "label": "Python — OAuth2 password grant + fetch resource", "code": _python_consumer(endpoints)})
        code_examples.append({"language": "curl", "label": "curl — get token + fetch resource", "code": _curl_consumer(endpoints)})
        code_examples.append({"language": "bash", "label": "fint-curl — official FINT CLI tool", "code": _bash_fint_curl(endpoints)})
    else:
        title = "Provider — levere data til FINT (adapter)"
        requirements = _requirements_provider()
        validation = _validation_provider()
        faq = _faq_provider()
        related = _related_provider()
        code_examples = [
            {"language": "python", "label": "Python — validate against JSON schema + push data to FINT", "code": _python_provider(endpoints)},
            {"language": "curl", "label": "curl — push data to FINT (adapter pattern)", "code": _curl_consumer(endpoints)},
        ]

    summary = (
        f"Integration blueprint for **{title}** in the **{env}** environment. "
        f"Use this to drive end-to-end work: get credentials from Kundeportalen, "
        f"configure the OAuth2 password grant, and start fetching (or pushing) data."
    )

    return {
        "client_type": client_type,
        "environment": env,
        "title": title,
        "summary": summary,
        "requirements": requirements,
        "endpoints": endpoints,
        "code_examples": code_examples,
        "validation_checklist": validation,
        "faq": faq,
        "related_guides": related,
    }
