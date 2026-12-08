"""HTTP security header and entrypoint verification tests."""


def test_security_headers_attached_to_responses(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "camera=()" in res.headers.get("Permissions-Policy", "")
    assert res.headers.get("Cross-Origin-Opener-Policy") == "same-origin"


def test_media_route_rejects_traversal_and_unknown_folder(client):
    assert client.get("/media/unknown_dir/test.png").status_code == 404
    assert client.get("/media/product_images/../../config.py").status_code == 404
