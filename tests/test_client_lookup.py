import pytest
from src.data.client_repository import ClientRepository
from src.api.main import search_clients, get_client_full_assessment

def test_client_repository_search():
    repo = ClientRepository.get_instance()
    results = repo.search_clients("464", limit=5)
    assert isinstance(results, list)
    assert len(results) > 0

def test_client_repository_assessment():
    repo = ClientRepository.get_instance()
    assessment = repo.get_full_client_assessment(464)
    assert assessment["client_id"] == "HC-00464"
    assert "risk_level" in assessment
    assert "demographic_summary" in assessment
    assert "recommended_actions" in assessment

def test_client_api_search_endpoint():
    res = search_clients(query="0", limit=5)
    assert res["count"] > 0
    assert "results" in res

def test_client_api_assessment_endpoint():
    res = get_client_full_assessment("HC-00464")
    assert res["client_id"] == "HC-00464"
    assert "risk_level" in res
