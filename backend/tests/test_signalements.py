"""Signalement d'un son par les utilisateurs et traitement par la modération."""

from conftest import bearer, make_token


def headers_for(name: str) -> dict:
    return bearer(make_token(sub=f"uuid-{name}", username=name))


def signales(client, admin_headers) -> dict[int, dict]:
    response = client.get("/sons/admin/signalements", headers=admin_headers)
    assert response.status_code == 200
    return {s["musique"]["id"]: s for s in response.json()}


def test_signaler_demande_un_compte(client):
    assert client.post("/sons/2/signalement", json={"motif": "son"}).status_code == 401


def test_motif_et_commentaire_valides(client):
    headers = headers_for("signaleur-strict")
    assert client.post("/sons/2/signalement", json={"motif": "nimporte"}, headers=headers).status_code == 422
    trop_long = {"motif": "autre", "commentaire": "x" * 301}
    assert client.post("/sons/2/signalement", json=trop_long, headers=headers).status_code == 422
    assert client.post("/sons/999999/signalement", json={"motif": "son"}, headers=headers).status_code == 404
    assert "son" in client.get("/sons/signalements/motifs").json()


def test_un_signalement_par_personne_puis_traitement(client, admin_headers):
    a, b = headers_for("signaleur-a"), headers_for("signaleur-b")
    assert client.post("/sons/9/signalement", json={"motif": "son"}, headers=a).status_code == 204
    # Signaler à nouveau remplace son signalement (pas de doublon)
    client.post("/sons/9/signalement", json={"motif": "mauvaise_info", "commentaire": "  paroles   limites "}, headers=a)
    client.post("/sons/9/signalement", json={"motif": "son"}, headers=b)

    son = signales(client, admin_headers)[9]
    assert son["nb"] == 2
    assert son["musique"]["titre"] and son["musique"]["cover"]
    motifs = {s["motif"]: s for s in son["signalements"]}
    assert motifs["mauvaise_info"]["commentaire"] == "paroles limites"
    assert motifs["mauvaise_info"]["libelle"].startswith("Mauvais")
    assert "user_id" not in son["signalements"][0]  # la modération ne voit pas qui a signalé

    assert client.get("/sons/admin/signalements", headers=a).status_code == 403
    assert client.delete("/sons/9/signalements", headers=a).status_code == 403
    assert client.delete("/sons/9/signalements", headers=admin_headers).status_code == 204
    assert 9 not in signales(client, admin_headers)


def test_suppression_de_compte_efface_ses_signalements(client, admin_headers):
    headers = headers_for("signaleur-parti")
    client.post("/sons/8/signalement", json={"motif": "autre"}, headers=headers)
    assert signales(client, admin_headers)[8]["nb"] == 1
    client.delete("/users/me", headers=headers)
    assert 8 not in signales(client, admin_headers)
