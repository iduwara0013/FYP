"""API smoke tests using FastAPI's TestClient (no external credentials)."""
from fastapi.testclient import TestClient

from src.api import app
from src.agent import service

client = TestClient(app)


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ai_health_returns_integration_status():
    response = client.get("/api/ai/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "llm" in body
    assert "neo4j" in body


def test_tools_listed():
    response = client.get("/tools")
    assert response.status_code == 200
    names = response.json()["tools"]
    assert "get_crop_relationships" in names


def test_ai_chat_returns_crop_recommendations_in_deterministic_mode(monkeypatch):
    monkeypatch.setattr(service, "generate_explanation", lambda *args, **kwargs: "Deterministic explanation")
    monkeypatch.setattr(
        service,
        "build_recommendations",
        lambda **kwargs: {
            "scored": [
                {
                    "cropId": "tomato",
                    "cropName": "Tomato",
                    "score": 88.0,
                    "predictedYield": 12.5,
                    "marketPrice": 180.0,
                    "expectedDemand": 45.0,
                    "expectedSupply": 20.0,
                    "demandGap": 25.0,
                    "expectedGrossRevenue": 225000.0,
                    "competitionLevel": "Low",
                    "riskLevel": "Low",
                    "reason": "Strong demand and low competition.",
                    "dataStatus": "ESTIMATED",
                    "factors": {
                        "yieldScore": 62.5,
                        "priceScore": 60.0,
                        "demandScore": 37.5,
                        "supplyGapScore": 77.8,
                        "competitionScore": 85.0,
                        "weatherScore": 70.0,
                        "revenueScore": 22.5,
                        "riskScore": 10.0,
                    },
                },
                {
                    "cropId": "cabbage",
                    "cropName": "Cabbage",
                    "score": 72.0,
                    "predictedYield": 10.0,
                    "marketPrice": 130.0,
                    "expectedDemand": 30.0,
                    "expectedSupply": 18.0,
                    "demandGap": 12.0,
                    "expectedGrossRevenue": 130000.0,
                    "competitionLevel": "Medium",
                    "riskLevel": "Medium",
                    "reason": "Balanced option.",
                    "dataStatus": "ESTIMATED",
                    "factors": {
                        "yieldScore": 50.0,
                        "priceScore": 43.3,
                        "demandScore": 25.0,
                        "supplyGapScore": 70.0,
                        "competitionScore": 55.0,
                        "weatherScore": 65.0,
                        "revenueScore": 13.0,
                        "riskScore": 35.0,
                    },
                },
            ],
            "data_sources": [
                {"source": "catalog", "timestamp": "", "status": "ESTIMATED", "url": ""}
            ],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/ai/chat",
        json={
            "message": "What should I grow in Kandy?",
            "language": "en",
            "location": "Kandy",
            "cultivatedArea": 1.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["requestId"].startswith("REQ-")
    assert body["type"] == "crop_recommendation"
    assert "best option is Tomato" in body["message"]
    assert len(body["recommendations"]) == 2
    assert body["recommendations"][0]["cropName"] == "Tomato"
    assert body["recommendations"][0]["reason"] == "Deterministic explanation"
    assert body["dataSources"][0]["source"] == "catalog"


def test_ai_chat_market_question_hides_recommendation_tiles(monkeypatch):
    monkeypatch.setattr(service, "generate_explanation", lambda *args, **kwargs: "Deterministic explanation")
    monkeypatch.setattr(
        service,
        "build_recommendations",
        lambda **kwargs: {
            "scored": [
                {
                    "cropId": "tomato",
                    "cropName": "Tomato",
                    "score": 88.0,
                    "predictedYield": 12.5,
                    "marketPrice": 180.0,
                    "expectedDemand": 45.0,
                    "expectedSupply": 20.0,
                    "demandGap": 25.0,
                    "expectedGrossRevenue": 225000.0,
                    "competitionLevel": "Low",
                    "riskLevel": "Low",
                    "reason": "Strong demand and low competition.",
                    "dataStatus": "ESTIMATED",
                    "factors": {
                        "yieldScore": 62.5,
                        "priceScore": 60.0,
                        "demandScore": 37.5,
                        "supplyGapScore": 77.8,
                        "competitionScore": 85.0,
                        "weatherScore": 70.0,
                        "revenueScore": 22.5,
                        "riskScore": 10.0,
                    },
                }
            ],
            "data_sources": [
                {"source": "catalog", "timestamp": "", "status": "ESTIMATED", "url": ""}
            ],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/ai/chat",
        json={
            "message": "Tell me market prices in Kandy",
            "language": "en",
            "location": "Kandy",
            "cultivatedArea": 1.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["type"] == "market_price"
    assert "Tomato: Rs.180/kg" in body["message"]
    assert body["recommendations"] == []


def test_ai_chat_general_question_uses_llm_answer(monkeypatch):
    monkeypatch.setattr(service, "generate_general_answer", lambda *args, **kwargs: "OOP stands for Object-Oriented Programming.")
    monkeypatch.setattr(
        service,
        "build_recommendations",
        lambda **kwargs: {
            "scored": [],
            "data_sources": [
                {"source": "catalog", "timestamp": "", "status": "ESTIMATED", "url": ""}
            ],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/ai/chat",
        json={
            "message": "What is OOP?",
            "language": "en",
            "location": "Kandy",
            "cultivatedArea": 1.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["type"] == "general_question"
    assert body["message"] == "OOP stands for Object-Oriented Programming."
    assert body["recommendations"] == []


def test_ai_recommendations_accepts_camelcase_schema(monkeypatch):
    monkeypatch.setattr(service, "generate_explanation", lambda *args, **kwargs: "Clear explanation")
    monkeypatch.setattr(
        service,
        "build_recommendations",
        lambda **kwargs: {
            "scored": [
                {
                    "cropId": "red-pumpkin",
                    "cropName": "Red pumpkin",
                    "score": 84.0,
                    "predictedYield": 12.0,
                    "marketPrice": 170.0,
                    "expectedDemand": 40.0,
                    "expectedSupply": 10.0,
                    "farmerCount": 3,
                    "demandGap": 30.0,
                    "expectedGrossRevenue": 2040000.0,
                    "competitionLevel": "Low",
                    "riskLevel": "Low",
                    "reason": "Good gap.",
                    "dataStatus": "REAL",
                    "factors": {
                        "yieldScore": 60.0,
                        "priceScore": 56.7,
                        "demandScore": 33.3,
                        "supplyGapScore": 87.5,
                        "competitionScore": 70.0,
                        "weatherScore": 85.0,
                        "revenueScore": 100.0,
                        "riskScore": 0.0,
                    },
                }
            ],
            "data_sources": [{"source": "firestore", "timestamp": "", "status": "REAL", "url": ""}],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/ai/recommendations",
        json={
            "farmerId": "farmer-1",
            "region": "Kandy",
            "district": "Kandy",
            "landAreaHa": 1.5,
            "hasIrrigation": False,
            "season": "Yala",
            "year": 2026,
            "language": "en",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["farmerId"] == "farmer-1"
    assert body["topRecommendations"][0]["cropName"] == "Red pumpkin"


def test_ai_what_if_uses_real_farmer_count_and_normalized_crop_id(monkeypatch):
    monkeypatch.setattr(
        service,
        "build_recommendations",
        lambda **kwargs: {
            "scored": [
                {
                    "cropId": "red-pumpkin",
                    "cropName": "Red pumpkin",
                    "score": 78.0,
                    "predictedYield": 12.0,
                    "marketPrice": 170.0,
                    "expectedDemand": 40.0,
                    "expectedSupply": 25.0,
                    "farmerCount": 12,
                    "demandGap": 15.0,
                    "expectedGrossRevenue": 2040000.0,
                    "competitionLevel": "Medium",
                    "riskLevel": "Low",
                    "reason": "Moderate competition.",
                    "dataStatus": "REAL",
                    "factors": {
                        "yieldScore": 60.0,
                        "priceScore": 56.7,
                        "demandScore": 33.3,
                        "supplyGapScore": 68.8,
                        "competitionScore": 45.0,
                        "weatherScore": 85.0,
                        "revenueScore": 100.0,
                        "riskScore": 0.0,
                    },
                }
            ],
            "data_sources": [],
            "warnings": [],
        },
    )

    response = client.post(
        "/api/ai/what-if",
        json={
            "cropId": "Red pumpkin",
            "cultivatedArea": 1.0,
            "season": "Yala",
            "year": 2026,
            "location": "Kandy",
            "district": "Kandy",
            "hasIrrigation": True,
            "language": "en",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["cropName"] == "Red pumpkin"
    assert body["before"]["competition"] == "Medium"
    assert body["after"]["supply"] == 37.0
    assert body["expectedProductionTonnes"] == 12.0
    assert body["expectedGrossRevenue"] > 0
