from app import app


def client():
    return app.test_client()


def test_health():
    r = client().get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_convert_km_to_mi():
    r = client().get("/convert?value=10&from=km&to=mi")
    assert r.status_code == 200
    assert abs(r.get_json()["result"] - 6.2137) < 0.001


def test_convert_invalid_value():
    assert client().get("/convert?value=abc&from=km&to=mi").status_code == 400


def test_convert_mismatched_units():
    assert client().get("/convert?value=1&from=km&to=kg").status_code == 400


def test_metrics_endpoint():
    client().get("/health")
    r = client().get("/metrics")
    assert r.status_code == 200
    assert b"http_requests_total" in r.data
