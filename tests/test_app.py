from app import app


def client():
    return app.test_client()


def test_health():
    r = client().get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_units():
    r = client().get("/units")
    assert r.status_code == 200
    assert "km" in r.get_json()["length"]
    assert "kg" in r.get_json()["mass"]


def test_convert_km_to_mi():
    r = client().get("/convert?value=10&from=km&to=mi")
    assert r.status_code == 200
    assert abs(r.get_json()["result"] - 6.2137) < 0.001


def test_convert_kg_to_lb():
    r = client().get("/convert?value=1&from=kg&to=lb")
    assert r.status_code == 200
    assert abs(r.get_json()["result"] - 2.2046) < 0.001


def test_convert_invalid_value():
    r = client().get("/convert?value=abc&from=km&to=mi")
    assert r.status_code == 400


def test_convert_missing_value():
    r = client().get("/convert?from=km&to=mi")
    assert r.status_code == 400


def test_convert_missing_units():
    r = client().get("/convert?value=10")
    assert r.status_code == 400


def test_convert_unsupported_units():
    r = client().get("/convert?value=10&from=km&to=unknown")
    assert r.status_code == 400


def test_convert_mismatched_units():
    r = client().get("/convert?value=1&from=km&to=kg")
    assert r.status_code == 400


def test_convert_nan():
    r = client().get("/convert?value=NaN&from=km&to=mi")
    assert r.status_code == 400


def test_convert_infinity():
    r = client().get("/convert?value=Infinity&from=km&to=mi")
    assert r.status_code == 400


def test_convert_negative_infinity():
    r = client().get("/convert?value=-Infinity&from=km&to=mi")
    assert r.status_code == 400


def test_convert_zero():
    r = client().get("/convert?value=0&from=km&to=mi")
    assert r.status_code == 200
    assert r.get_json()["result"] == 0


def test_metrics_endpoint():
    client().get("/health")
    r = client().get("/metrics")
    assert r.status_code == 200
    assert b"http_requests_total" in r.data