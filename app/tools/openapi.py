"""
OpenAPI 3.0 specification generator for FINT API.

Generates a machine-readable OpenAPI 3.0 YAML document describing the FINT API
surface — OAuth2 token endpoint, HAL+JSON resources, JSON Schema registry,
test client, and Kundeportalen.
"""
from typing import Dict, Any
from app.services.fint_service import FINT_ENVIRONMENTS


def _base_url(env: str) -> str:
    return FINT_ENVIRONMENTS.get(env, FINT_ENVIRONMENTS["play-with-fint"])["base_url"]


def generate_openapi_spec(environment: str = "play-with-fint") -> Dict[str, Any]:
    env = (environment or "play-with-fint").lower().strip()
    if env not in FINT_ENVIRONMENTS:
        raise ValueError(f"Unknown environment: '{environment}'. Use one of: play-with-fint, beta, api.")

    base = _base_url(env)
    idp_url = "https://idp.felleskomponent.no/nidp/oauth/nam/token"
    schema_url = "https://schema.fintlabs.no"
    kunde_url = "https://kunde.felleskomponent.no"

    spec: Dict[str, Any] = {
        "openapi": "3.0.3",
        "info": {
            "title": f"FINT API — {env.upper()} environment",
            "description": (
                "OpenAPI 3.0 specification for the FINT (Felles Integrasjons-Tjeneste) API. "
                "FINT is a data integration platform for Norwegian municipalities and county "
                "authorities, providing normalised access to data from multiple fagsystemer "
                "through a single HAL+JSON API.\n\n"
                "**Environment:** " + env + "\n"
                "**Base URL:** " + base + "\n"
                "**Token endpoint:** " + idp_url + "\n"
                "**Schema registry:** " + schema_url + "\n"
                "**Kundeportalen:** " + kunde_url
            ),
            "version": "1.0.0",
            "contact": {
                "name": "Novari IKS",
                "url": "https://novari.no",
            },
            "x-documentation": "https://www.fintlabs.no",
            "x-kundeportalen": kunde_url,
            "x-schema-registry": schema_url,
        },
        "servers": [
            {"url": base, "description": f"FINT {env} — API base URL"},
            {"url": idp_url, "description": "FINT Identity Provider — OAuth2 token endpoint"},
        ],
        "tags": [
            {"name": "Authentication", "description": "OAuth2 Resource Owner Password Credentials flow"},
            {"name": "Resources", "description": "HAL+JSON resources from FINT's information model"},
            {"name": "Schemas", "description": "JSON Schema registry for validation"},
        ],
        "paths": {
            "/administrasjon/organisasjon/organisasjonselement": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "List organisation elements",
                    "description": "Returns a HAL+JSON collection of organisation elements.",
                    "operationId": "getOrganisasjonselement",
                    "parameters": [
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}, "description": "Organisation domain (assetId from Kundeportalen)."},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}, "description": "Client username from Kundeportalen."},
                    ],
                    "responses": {
                        "200": {"description": "HAL+JSON collection of organisation elements."},
                        "401": {"description": "Invalid or expired access_token."},
                    },
                    "security": [{"bearerAuth": []}],
                }
            },
            "/administrasjon/personal/personalressurs": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "List personal resources (employees / ansatte)",
                    "description": "Returns a HAL+JSON collection of personal resources (employees). Each entry contains ansattnummer, brukernavn, and links to the person.",
                    "operationId": "getPersonalressurs",
                    "parameters": [
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "HAL+JSON collection of Personalressurs."}, "401": {"description": "Unauthorized."}},
                    "security": [{"bearerAuth": []}],
                }
            },
            "/administrasjon/personal/person/fodselsnummer/{{fodselsnummer}}": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "Get a person (ansatt) by fødselsnummer",
                    "description": "Returns a single Person resource looked up by Norwegian national identity number. The response includes navn, fodselsnummer, kontaktinformasjon, postadresse, bostedsadresse, fodselsdato, and _links to related resources.",
                    "operationId": "getPersonByFnr",
                    "parameters": [
                        {"name": "fodselsnummer", "in": "path", "required": True, "schema": {"type": "string", "example": "14013956789"}, "description": "11-digit Norwegian national identity number (fødselsnummer)."},
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {
                        "200": {"description": "Person resource", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Person"}}}},
                        "404": {"description": "Person not found."},
                    },
                    "security": [{"bearerAuth": []}],
                }
            },
            "/utdanning/elev/elev": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "List students (elever)",
                    "description": "Returns a HAL+JSON collection of students.",
                    "operationId": "getElev",
                    "parameters": [
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "HAL+JSON collection."}, "401": {"description": "Unauthorized."}},
                    "security": [{"bearerAuth": []}],
                }
            },
            "/utdanning/elev/elev/elevnummer/{{elevnummer}}": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "Get a student (elev) by elevnummer",
                    "description": "Returns a single Elev resource looked up by student number.",
                    "operationId": "getElevByNummer",
                    "parameters": [
                        {"name": "elevnummer", "in": "path", "required": True, "schema": {"type": "string", "example": "500002"}, "description": "Student number (elevnummer)."},
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {
                        "200": {"description": "Elev resource", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Elev"}}}},
                        "404": {"description": "Elev not found."},
                    },
                    "security": [{"bearerAuth": []}],
                }
            },
            "/utdanning/elev/person/fodselsnummer/{{fodselsnummer}}": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "Get a student's person by fødselsnummer",
                    "description": "Returns a Person resource for a student (elev), looked up by fødselsnummer. The response includes navn, fodselsnummer, kontaktinformasjon, postadresse, bostedsadresse, fodselsdato, and _links to the elev resource.",
                    "operationId": "getElevPersonByFnr",
                    "parameters": [
                        {"name": "fodselsnummer", "in": "path", "required": True, "schema": {"type": "string", "example": "18010197461"}, "description": "11-digit Norwegian national identity number."},
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {
                        "200": {"description": "Person resource (elev)", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Person"}}}},
                        "404": {"description": "Person not found."},
                    },
                    "security": [{"bearerAuth": []}],
                }
            },
            "/utdanning/skole/skole": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "List schools",
                    "operationId": "getSkole",
                    "parameters": [
                        {"name": "x-org-id", "in": "header", "required": True, "schema": {"type": "string"}},
                        {"name": "x-client", "in": "header", "required": True, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "HAL+JSON collection."}},
                    "security": [{"bearerAuth": []}],
                }
            },
            "/nidp/oauth/nam/token": {
                "post": {
                    "tags": ["Authentication"],
                    "summary": "OAuth2 token endpoint (Resource Owner Password Credentials)",
                    "description": "Exchange client credentials + user credentials for a Bearer access_token.",
                    "operationId": "getToken",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/x-www-form-urlencoded": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "grant_type": {"type": "string", "enum": ["password"]},
                                        "username": {"type": "string", "description": "Service account username from Kundeportalen."},
                                        "password": {"type": "string", "description": "Service account password from Kundeportalen."},
                                        "scope": {"type": "string", "example": "fint-client"},
                                    },
                                    "required": ["grant_type", "username", "password"],
                                }
                            }
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "Token response",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "access_token": {"type": "string"},
                                            "token_type": {"type": "string", "example": "Bearer"},
                                            "expires_in": {"type": "integer", "example": 3600},
                                            "scope": {"type": "string"},
                                        },
                                    }
                                }
                            },
                        },
                        "401": {"description": "Invalid client credentials."},
                    },
                    "security": [{"client_secret_basic": []}],
                }
            },
            "/test-client/": {
                "get": {
                    "tags": ["Resources"],
                    "summary": "Web-based test client",
                    "description": "Interactive web client for exploring FINT data. No auth required for play-with-fint.",
                    "operationId": "testClient",
                    "responses": {"200": {"description": "HTML test client interface."}},
                }
            },
        },
        "components": {
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "Access token obtained from the OAuth2 password grant endpoint.",
                },
                "client_secret_basic": {
                    "type": "http",
                    "scheme": "basic",
                    "description": "HTTP Basic Auth with client_id:client_secret from Kundeportalen.",
                },
            },
            "schemas": {
                "Person": {
                    "type": "object",
                    "description": "A person (elev or ansatt) in FINT. Returned by /utdanning/elev/person/fodselsnummer/{fnr} and /administrasjon/personal/person/fodselsnummer/{fnr}.",
                    "properties": {
                        "navn": {
                            "type": "object",
                            "description": "Person's name.",
                            "properties": {
                                "etternavn": {"type": "string", "example": "Hansen", "description": "Surname."},
                                "fornavn": {"type": "string", "example": "Leona", "description": "First name."},
                            },
                        },
                        "fodselsnummer": {
                            "type": "object",
                            "description": "Norwegian national identity number.",
                            "properties": {
                                "identifikatorverdi": {"type": "string", "example": "18010197461", "description": "11-digit fødselsnummer."},
                            },
                        },
                        "fodselsdato": {"type": "string", "format": "date-time", "example": "2001-01-18T00:00:00Z", "description": "Date of birth."},
                        "kontaktinformasjon": {
                            "type": "object",
                            "description": "Contact information.",
                            "properties": {
                                "epostadresse": {"type": "string", "format": "email", "example": "LeonaHansen@dayrep.com"},
                                "mobiltelefonnummer": {"type": "string", "example": "41109815"},
                            },
                        },
                        "postadresse": {
                            "type": "object",
                            "description": "Postal address.",
                            "properties": {
                                "adresselinje": {"type": "array", "items": {"type": "string"}, "example": ["Scheitlies gate 48"]},
                                "postnummer": {"type": "string", "example": "3045"},
                                "poststed": {"type": "string", "example": "Drammen"},
                            },
                        },
                        "bostedsadresse": {
                            "type": "object",
                            "description": "Residential address.",
                            "properties": {
                                "adresselinje": {"type": "array", "items": {"type": "string"}, "example": ["Scheitlies gate 48"]},
                                "postnummer": {"type": "string", "example": "3045"},
                                "poststed": {"type": "string", "example": "Drammen"},
                            },
                        },
                        "_links": {
                            "type": "object",
                            "description": "HAL links to related resources.",
                            "properties": {
                                "self": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}},
                                "elev": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}, "description": "Link to the elev resource (only for students)."},
                                "personalressurs": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}, "description": "Link to the personalressurs resource (only for employees)."},
                            },
                        },
                    },
                },
                "Elev": {
                    "type": "object",
                    "description": "A student (elev) in FINT. Contains elevnummer, brukernavn, elevforhold, and links to person and skole.",
                    "properties": {
                        "elevnummer": {
                            "type": "object",
                            "properties": {
                                "identifikatorverdi": {"type": "string", "example": "500002", "description": "Student number."},
                            },
                        },
                        "brukernavn": {"type": "string", "example": "leona.hansen@viken.no", "description": "Feide/SSO username."},
                        "_links": {
                            "type": "object",
                            "properties": {
                                "self": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}},
                                "person": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}, "description": "Link to the person resource."},
                                "skole": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}, "description": "Link to the school resource."},
                            },
                        },
                    },
                },
                "Personalressurs": {
                    "type": "object",
                    "description": "An employee (ansatt / personalressurs) in FINT. Contains ansattnummer, brukernavn, and links to person.",
                    "properties": {
                        "ansattnummer": {
                            "type": "object",
                            "properties": {
                                "identifikatorverdi": {"type": "string", "example": "12345", "description": "Employee number."},
                            },
                        },
                        "brukernavn": {"type": "string", "example": "leona.hansen@viken.no", "description": "Feide/SSO username."},
                        "_links": {
                            "type": "object",
                            "properties": {
                                "self": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}},
                                "person": {"type": "array", "items": {"$ref": "#/components/schemas/HalLink"}, "description": "Link to the person resource."},
                            },
                        },
                    },
                },
                "HalLink": {
                    "type": "object",
                    "properties": {
                        "href": {"type": "string", "format": "uri", "example": "https://play-with-fint.felleskomponent.no/utdanning/elev/person/fodselsnummer/18010197461"},
                    },
                },
                "HalCollection": {
                    "type": "object",
                    "properties": {
                        "_embedded": {
                            "type": "object",
                            "properties": {
                                "_entries": {"type": "array", "items": {"type": "object"}},
                            },
                        },
                        "_links": {
                            "type": "object",
                            "properties": {
                                "self": {"type": "object", "properties": {"href": {"type": "string"}}},
                                "next": {"type": "object", "properties": {"href": {"type": "string"}}},
                                "prev": {"type": "object", "properties": {"href": {"type": "string"}}},
                                "first": {"type": "object", "properties": {"href": {"type": "string"}}},
                                "last": {"type": "object", "properties": {"href": {"type": "string"}}},
                            },
                        },
                        "total_items": {"type": "integer"},
                        "size": {"type": "integer"},
                    },
                },
            },
        },
        "x-environments": {
            "play-with-fint": {"base_url": "https://play-with-fint.felleskomponent.no", "auth_required": False},
            "beta": {"base_url": "https://beta.felleskomponent.no", "auth_required": True},
            "api": {"base_url": "https://api.felleskomponent.no", "auth_required": True},
        },
        "x-domains": {
            "administrasjon": ["organisasjon/organisasjonselement", "personal/personalressurs", "arkiv/sak"],
            "utdanning": ["elev/elev", "elev/elevforhold", "skole/skole", "timeplan/undervisningsgruppe"],
            "okonomi": ["regnskap/budsjett", "regnskap/faktura"],
            "felles": ["person/person", "kodeverk/kodeverk"],
        },
        "x-notes": [
            "FINT uses OAuth2 Resource Owner Password Credentials grant (grant_type=password).",
            "Credentials are obtained from Kundeportalen at https://kunde.felleskomponent.no.",
            "All responses are HAL+JSON with _embedded._entries for resources and _links for pagination.",
            "JSON Schemas for all information model classes are at https://schema.fintlabs.no/<domain>/<class>.json.",
            "The test-client at /test-client/ allows interactive exploration without code.",
            "Play-with-FINT is a sandbox environment — no authentication required for the test-client.",
            "Token caching is recommended; the fint-curl script uses a 3500-second TTL.",
            "Always send x-org-id and x-client headers on API requests.",
            "For federated access (Azure AD), see the federation guide at https://www.fintlabs.no/#/technical/federation.",
        ],
    }

    return spec


def get_openapi_spec(environment: str = "play-with-fint") -> Dict[str, Any]:
    env = (environment or "play-with-fint").lower().strip()
    spec = generate_openapi_spec(env)
    return {
        "environment": env,
        "spec_url": f"{_base_url(env)}/test-client/",
        "openapi_spec": spec,
    }
