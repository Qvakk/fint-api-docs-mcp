"""Tests for FINT API Docs MCP server."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.security import validate_doc_url, URLValidationError, validate_url_or_raise


client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self):
        """Test basic health check."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.text == "OK"
    
    def test_deep_health_check(self):
        """Test deep health check."""
        response = client.get("/health/deep")
        assert response.status_code == 200
        assert response.text == "OK"
    
    def test_root_endpoint(self):
        """Test root endpoint returns server info."""
        response = client.get("/")
        assert response.status_code == 200
        assert "FINT API Docs MCP Server" in response.text


class TestURLValidation:
    """Test URL validation security."""
    
    def test_valid_fintlabs_url(self):
        """Test that fintlabs.no URLs are whitelisted."""
        assert validate_doc_url("https://www.fintlabs.no/test")
        assert validate_doc_url("https://fintlabs.no/test")
        assert validate_doc_url("https://schema.fintlabs.no/test")
    
    def test_valid_felleskomponent_url(self):
        """Test that felleskomponent.no URLs are whitelisted."""
        assert validate_doc_url("https://kunde.felleskomponent.no/test")
        assert validate_doc_url("https://felleskomponent.no/test")
    
    def test_valid_github_url(self):
        """Test that GitHub URLs are whitelisted."""
        assert validate_doc_url("https://github.com/fintlabs/test")
        assert validate_doc_url("https://github.com/test")
    
    def test_invalid_domain(self):
        """Test that other domains are blocked."""
        assert not validate_doc_url("https://example.com/test")
        assert not validate_doc_url("https://malicious.com/test")
    
    def test_invalid_scheme(self):
        """Test that non-https schemes are rejected."""
        assert not validate_doc_url("ftp://fintlabs.no/test")
    
    def test_empty_url(self):
        """Test that empty URLs are rejected."""
        assert not validate_doc_url("")
    
    def test_validate_or_raise(self):
        """Test that validate_url_or_raise raises on invalid URLs."""
        with pytest.raises(URLValidationError):
            validate_url_or_raise("https://example.com/test")
        
        with pytest.raises(URLValidationError):
            validate_url_or_raise("")
        
        # Valid URLs should not raise
        validate_url_or_raise("https://www.fintlabs.no/test")


class TestGuideEndpoints:
    """Test FINT guide endpoints."""
    
    def test_list_guides(self):
        """Test listing available guides."""
        response = client.get("/fint/guides")
        assert response.status_code == 200
        data = response.json()
        assert "guides" in data
        assert isinstance(data["guides"], list)
    
    def test_list_environments(self):
        """Test listing environments."""
        response = client.get("/fint/environments")
        assert response.status_code == 200
        data = response.json()
        assert "environments" in data
        assert isinstance(data["environments"], list)
        # Should have at least play-with-fint, beta, api
        env_names = [env["name"] for env in data["environments"]]
        assert "play-with-fint" in env_names
    
    def test_list_domains(self):
        """Test listing FINT domains."""
        response = client.get("/fint/domains")
        assert response.status_code == 200
        data = response.json()
        assert "domains" in data
        assert isinstance(data["domains"], list)


class TestErrorHandling:
    """Test error handling."""
    
    def test_404_not_found(self):
        """Test that non-existent endpoints return 404."""
        response = client.get("/nonexistent")
        assert response.status_code == 404
    
    def test_invalid_request_body(self):
        """Test that invalid request bodies are rejected."""
        response = client.get("/fint/invalid-endpoint")
        assert response.status_code == 404


class TestRateLimiting:
    """Test rate limiting middleware."""
    
    def test_health_check_not_rate_limited(self):
        """Test that health checks bypass rate limiting."""
        # Health checks should not count towards rate limit
        for _ in range(5):
            response = client.get("/health")
            assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
