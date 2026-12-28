"""Unit tests for the Supabase private object storage adapter (mocked HTTP, zero live credentials)."""

from unittest.mock import MagicMock, patch

import pytest

from app.services import storage_service


def test_supabase_private_upload_delete_and_signed_url(monkeypatch):
    monkeypatch.setattr(storage_service, "STORAGE_BACKEND", "supabase")
    monkeypatch.setattr(storage_service, "SUPABASE_URL", "https://proj.supabase.co")
    monkeypatch.setattr(storage_service, "SUPABASE_SERVICE_ROLE_KEY", "fake-service-role-key")
    monkeypatch.setattr(storage_service, "SUPABASE_STORAGE_BUCKET", "hermeneus-private-reports")

    post_resp = MagicMock(status_code=200)
    post_resp.json.return_value = {"signedURL": "/object/sign/hermeneus-private-reports/u1/r1.docx?token=abc"}
    del_resp = MagicMock(status_code=200)

    with patch("app.services.storage_service.httpx.post", return_value=post_resp) as mock_post, patch(
        "app.services.storage_service.httpx.delete", return_value=del_resp
    ) as mock_del:
        rel = storage_service.save_private_document("u1", "r1", b"PK\x03\x04test", ".docx")
        assert rel == "u1/r1.docx"
        assert mock_post.call_args.args[0] == (
            "https://proj.supabase.co/storage/v1/object/hermeneus-private-reports/u1/r1.docx"
        )
        assert mock_post.call_args.kwargs["headers"]["x-upsert"] == "false"

        signed = storage_service.create_private_signed_url(rel, expires_in=90)
        assert signed.startswith("https://proj.supabase.co/storage/v1/object/sign/")

        storage_service.delete_private_document(rel)
        assert mock_del.call_args.args[0] == (
            "https://proj.supabase.co/storage/v1/object/hermeneus-private-reports/u1/r1.docx"
        )


def test_supabase_storage_missing_config_fails_closed(monkeypatch):
    monkeypatch.setattr(storage_service, "STORAGE_BACKEND", "supabase")
    monkeypatch.setattr(storage_service, "SUPABASE_URL", "")
    monkeypatch.setattr(storage_service, "SUPABASE_SERVICE_ROLE_KEY", "")

    with pytest.raises(RuntimeError, match="SUPABASE_URL"):
        storage_service.save_private_document("u1", "r1", b"data", ".txt")
