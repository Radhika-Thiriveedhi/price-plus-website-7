"""Security tests for file upload extension allowlists and media serving."""
import io
import os

from werkzeug.datastructures import FileStorage

from app.utils.validators import resolve_safe_file, save_uploaded_file


def test_save_uploaded_file_rejects_disallowed_extensions(app, tmp_path):
    app.config["UPLOAD_ROOT"] = str(tmp_path)
    with app.app_context():
        bad = FileStorage(stream=io.BytesIO(b"<svg/>"), filename="xss.svg")
        assert save_uploaded_file(bad, "price_evidence") is None

        pdf = FileStorage(stream=io.BytesIO(b"%PDF-1.4"), filename="doc.pdf")
        assert save_uploaded_file(pdf, "price_evidence", allow_pdf=False) is None
        saved_pdf = save_uploaded_file(pdf, "shop_documents", prefix="doc", allow_pdf=True)
        assert saved_pdf is not None and saved_pdf.endswith(".pdf")


def test_saved_image_served_safely_by_media_route(client, app, tmp_path):
    app.config["UPLOAD_ROOT"] = str(tmp_path)
    with app.app_context():
        img = FileStorage(stream=io.BytesIO(b"PNGDATA"), filename="receipt.png")
        stored = save_uploaded_file(img, "price_evidence", prefix="bill")
        assert os.path.isfile(os.path.join(tmp_path, "price_evidence", stored))
        assert resolve_safe_file(os.path.join(tmp_path, "price_evidence"), "../secret.txt") is None

    res = client.get(f"/media/price_evidence/{stored}")
    assert res.status_code == 200
    assert res.data == b"PNGDATA"
