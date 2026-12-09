from src.services import crop_plan_service


def test_completed_plans_do_not_count_as_future_supply(monkeypatch):
    base = {"cropId": "Tomato", "season": "Maha", "year": 2026, "location": "Kandy", "cultivatedArea": 1, "predictedProduction": 10}
    monkeypatch.setattr(crop_plan_service.firebase_service, "get_collection_documents", lambda _: [
        dict(base, farmerId="active", status="active"),
        dict(base, farmerId="harvested", status="completed"),
        dict(base, farmerId="cancelled", status="cancelled"),
    ])
    result = crop_plan_service.get_planned_supply("Tomato", "Maha", 2026, "Kandy")
    assert result["farmerCount"] == 1
    assert result["expectedProductionTonnes"] == 10
    assert result["plannedAreaHa"] == 1


def test_planned_supply_matches_hyphenated_and_display_crop_names(monkeypatch):
    monkeypatch.setattr(crop_plan_service.firebase_service, "get_collection_documents", lambda _: [
        {"farmerId": "f1", "cropId": "red-pumpkin", "cropName": "Red pumpkin", "season": "Yala", "year": 2026, "cultivatedArea": 2.0, "predictedProduction": 24.0, "status": "active"},
        {"farmerId": "f2", "cropId": "Red pumpkin", "season": "Yala", "year": 2026, "cultivatedArea": 1.0, "predictedProduction": 12.0, "status": "active"},
    ])
    result = crop_plan_service.get_planned_supply("Red pumpkin", "Yala", 2026)
    assert result["farmerCount"] == 2
    assert result["expectedProductionTonnes"] == 36.0
    assert result["plannedAreaHa"] == 3.0


def test_buyer_demand_adds_to_estimated_demand(monkeypatch):
    from src.services import demand_service, firebase_service

    def fake_docs(collection: str):
        if collection == "purchase_requests":
            return [{"cropName": "Tomato", "required_quantity": 5000, "status": "active"}]
        if collection == "buyers":
            return [{"preferred_crop": "Tomato, Carrot", "required_quantity": 4000}]
        return []

    monkeypatch.setattr(firebase_service, "get_collection_documents", fake_docs)
    tonnes = demand_service.get_buyer_demand_tonnes("Tomato")
    # 5000 kg (5t) + half of 4000 kg (2t) = 7.0 tonnes
    assert tonnes == 7.0


def test_what_if_returns_sinhala_message():
    from src.agent.simulation import CropSnapshot, run_what_if

    snap = CropSnapshot(
        crop_id="tomato",
        crop_name="Tomato",
        expected_demand=50.0,
        expected_supply=20.0,
        farmer_count=2,
        predicted_yield=10.0,
        market_price=150.0,
        weather_suitability=80.0,
        risk_score=0.0,
    )
    res = run_what_if(snap, 1.0, language="si")
    assert "ටොන්" in res.message
    assert "රු." in res.message
