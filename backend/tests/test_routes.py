"""Ordre des routes et bugs corrigés."""

from fastapi.routing import APIRoute

from api.organisations import router as organisations_router
from api.sons import _coerce_status
from models.models import StatutMusique


def test_routes_fixes_avant_org_id():
    routes = [r.path for r in organisations_router.routes if isinstance(r, APIRoute)]
    dynamic = routes.index("/organisations/{org_id}")
    for fixed in ("/organisations/list", "/organisations/all-org", "/organisations/parents"):
        assert routes.index(fixed) < dynamic, f"{fixed} doit être déclarée avant /{{org_id}}"


def test_parents_repond(client):
    response = client.get("/organisations/parents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_coerce_status():
    assert _coerce_status("masquee") == StatutMusique.MASQUEE
    assert _coerce_status("VALIDEE") == StatutMusique.VALIDEE
    assert _coerce_status("nimporte") is None
    assert _coerce_status(None) is None
