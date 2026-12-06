"""Authentification Keycloak, rôle admin et accès admin temporaire."""

from conftest import bearer, make_token


def test_sans_token_401(client):
    assert client.get("/users/current").status_code == 401


def test_ancien_contournement_refuse(client):
    # Avant : le token était le username → « Bearer admin » donnait les droits admin
    assert client.get("/users/current", headers=bearer("admin")).status_code == 401


def test_profil_lu_depuis_le_token(client, user_headers):
    response = client.get("/users/current", headers=user_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["username_minet"] == "etudiant"
    assert body["prenom"] == "Prénom"
    assert body["admin"] is False
    assert "keycloak_id" not in body and "email" not in body


def test_token_expire_401(client):
    assert client.get("/users/current", headers=bearer(make_token(exp=1))).status_code == 401


def test_token_autre_client_401(client):
    assert client.get("/users/current", headers=bearer(make_token(azp="autre-appli"))).status_code == 401


def test_routes_admin_refusees_aux_etudiants(client, user_headers):
    assert client.get("/organisations/all-org", headers=user_headers).status_code == 403
    assert client.patch("/organisations/1", json={}, headers=user_headers).status_code == 403
    assert client.patch("/sons/1", data={"titre": "x"}, headers=user_headers).status_code == 403
    assert client.get("/sons/admin/all", headers=user_headers).status_code == 403


def test_role_keycloak_donne_admin(client, admin_headers):
    assert client.get("/users/current", headers=admin_headers).json()["admin"] is True
    assert client.get("/organisations/all-org", headers=admin_headers).status_code == 200


def test_admin_temporaire_accepte_en_local(local_client):
    response = local_client.get("/users/current", headers=bearer("jeton-admin-de-test"))
    assert response.status_code == 200
    assert response.json()["admin"] is True


def test_admin_temporaire_refuse_hors_local(client):
    # TestClient se présente comme « testclient », pas 127.0.0.1
    assert client.get("/users/current", headers=bearer("jeton-admin-de-test")).status_code == 401
