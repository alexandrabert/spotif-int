"""Gestion des vedettes depuis la modération."""

from conftest import bearer, make_token


def ids(client, path, headers=None) -> list[int]:
    response = client.get(path, headers=headers)
    assert response.status_code == 200
    return [m["id"] for m in response.json()]


def test_vedettes_reservees_aux_admins(client):
    user = bearer(make_token(sub="uuid-fan", username="fan"))
    assert client.get("/sons/admin/vedettes", headers=user).status_code == 403
    assert client.put("/sons/1/vedette", headers=user).status_code == 403
    assert client.delete("/sons/1/vedette", headers=user).status_code == 403


def test_ajouter_puis_retirer_une_vedette(client, admin_headers):
    vedettes = ids(client, "/sons/admin/vedettes", admin_headers)
    son = next(i for i in ids(client, "/sons/all") if i not in vedettes)

    assert client.put(f"/sons/{son}/vedette", headers=admin_headers).status_code == 204
    assert client.put(f"/sons/{son}/vedette", headers=admin_headers).status_code == 204  # pas de doublon
    assert ids(client, "/sons/admin/vedettes", admin_headers).count(son) == 1
    assert son in ids(client, "/sons/vedettes")

    assert client.delete(f"/sons/{son}/vedette", headers=admin_headers).status_code == 204
    assert son not in ids(client, "/sons/admin/vedettes", admin_headers)
    assert son not in ids(client, "/sons/vedettes")


def test_seul_un_son_en_ligne_peut_etre_en_vedette(client, admin_headers):
    user = bearer(make_token(sub="uuid-proposeur-vedette", username="proposeur-vedette"))
    proposition = client.post(
        "/sons", data={"titre": "Pas encore validé", "organisation_id": "2"},
        files={"audio_file": ("son.mp3", b"ID3" + b"\0" * 1000, "audio/mpeg")}, headers=user,
    )
    assert proposition.status_code == 201, proposition.text
    hors_ligne = proposition.json()["id"]
    assert client.put(f"/sons/{hors_ligne}/vedette", headers=admin_headers).status_code == 400
    assert client.put("/sons/999999/vedette", headers=admin_headers).status_code == 404
