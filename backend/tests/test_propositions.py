"""Proposition de sons par les utilisateurs, puis modération."""

import pytest
from conftest import bearer, make_token

import api.sons as sons_api
from models.models import Musique, StatutMusique
from services.audio_dowloader import LinkError
from services.download_queue import needs_download

MP3 = ("son.mp3", b"ID3" + b"\0" * 1000, "audio/mpeg")


def headers_for(name: str) -> dict:
    return bearer(make_token(sub=f"uuid-{name}", username=name))


@pytest.fixture(autouse=True)
def checked_links(monkeypatch):
    """Vérification des liens simulée (pas d'accès à YouTube / SoundCloud pendant les tests)."""
    checked = []

    def fake_check(url):
        checked.append(url)
        if "introuvable" in url:
            raise LinkError("Lien illisible : morceau privé, supprimé ou introuvable")

    monkeypatch.setattr(sons_api, "check_link", fake_check)
    return checked


@pytest.fixture
def downloads(monkeypatch):
    """Enregistre les téléchargements YouTube / SoundCloud demandés au lieu de les lancer
    (la file reçoit aussi les fichiers envoyés, pour la normalisation du volume : pas comptés ici)."""
    scheduled = []
    monkeypatch.setattr(
        sons_api, "schedule_download", lambda musique: needs_download(musique) and scheduled.append(musique.id)
    )
    return scheduled


def propose(client, headers, files=None, **data):
    payload = {"titre": "Mon super son", "organisation_id": "2", **data}
    return client.post("/sons", data=payload, files=files or {}, headers=headers)


def test_proposition_sans_compte_401(client):
    assert propose(client, {}, files={"audio_file": MP3}).status_code == 401


def test_proposition_avec_fichier(client):
    headers = headers_for("proposeur")
    response = propose(client, headers, files={"audio_file": MP3}, status="validee")
    assert response.status_code == 201, response.text
    son = response.json()
    assert son["status"] == "en_attente"  # le statut envoyé est ignoré
    assert son["audio_url"].startswith("media/uploads/audio/")

    # Invisible du public, visible dans « mes propositions »
    assert son["id"] not in [s["id"] for s in client.get("/sons/recent").json()]
    assert client.get(f"/sons/{son['id']}").status_code == 404
    mine = client.get("/sons/mine", headers=headers).json()
    assert [s["id"] for s in mine] == [son["id"]]
    # … mais pas dans celles des autres
    assert client.get("/sons/mine", headers=headers_for("autre")).json() == []


def test_proposition_lien_youtube_seul(client, downloads):
    response = propose(client, headers_for("yt"), lien_ext="https://youtu.be/abc123")
    assert response.status_code == 201
    assert downloads == []  # pas de téléchargement avant validation


@pytest.mark.parametrize(
    "data, files",
    [
        ({}, None),  # aucune source
        ({"lien_ext": "https://youtube.com.evil.fr/watch"}, {"audio_file": MP3}),
        ({"titre": "x"}, {"audio_file": MP3}),
        ({"organisation_id": "9999"}, {"audio_file": MP3}),
    ],
)
def test_propositions_invalides_400(client, data, files):
    assert propose(client, headers_for("invalide"), files=files, **data).status_code == 400


def test_soundcloud_accepte_avec_fichier(client, checked_links):
    response = propose(
        client, headers_for("sc"), files={"audio_file": MP3}, lien_ext="https://soundcloud.com/asso/son"
    )
    assert response.status_code == 201
    assert checked_links == []  # le fichier sert de source : lien juste affiché


def test_lien_soundcloud_seul(client, admin_headers, downloads, checked_links):
    lien = "https://soundcloud.com/asso/son"
    response = propose(client, headers_for("sc-seul"), lien_ext=lien)
    assert response.status_code == 201, response.text
    assert checked_links == [lien]
    assert downloads == []  # converti seulement après validation
    son_id = response.json()["id"]
    client.patch(f"/sons/{son_id}", data={"status": "validee"}, headers=admin_headers)
    assert downloads == [son_id]


def test_lien_illisible_refuse_tout_de_suite(client):
    response = propose(client, headers_for("illisible"), lien_ext="https://youtu.be/introuvable")
    assert response.status_code == 400
    assert "introuvable" in response.json()["detail"]


def test_limite_de_propositions_en_attente(client):
    headers = headers_for("spammeur")
    for _ in range(sons_api.MAX_PENDING_PER_USER):
        assert propose(client, headers, lien_ext="https://youtu.be/abc").status_code == 201
    assert propose(client, headers, lien_ext="https://youtu.be/abc").status_code == 429


def test_validation_publie_et_lance_le_telechargement(client, admin_headers, downloads):
    son_id = propose(client, headers_for("valide"), lien_ext="https://youtu.be/xyz").json()["id"]
    response = client.patch(f"/sons/{son_id}", data={"status": "validee"}, headers=admin_headers)
    assert response.status_code == 200
    assert downloads == [son_id]
    # Dernière musique publiée : elle passe en vedette (et donc pas dans les derniers ajouts)
    assert son_id in [s["id"] for s in client.get("/sons/vedettes").json()]


def test_refus(client, admin_headers):
    headers = headers_for("refuse")
    son_id = propose(client, headers, files={"audio_file": MP3}).json()["id"]
    assert client.patch(f"/sons/{son_id}", data={"status": "refusee"}, headers=admin_headers).status_code == 200
    assert client.get(f"/sons/{son_id}").status_code == 404
    assert client.get("/sons/mine", headers=headers).json()[0]["status"] == "refusee"


def test_statut_inconnu_400(client, admin_headers):
    assert client.patch("/sons/1", data={"status": "nimporte"}, headers=admin_headers).status_code == 400


@pytest.mark.parametrize("lien", ["https://youtu.be/abc", "https://soundcloud.com/asso/son"])
def test_pas_de_telechargement_avant_validation(lien):
    assert not needs_download(Musique(titre="t", organisation_id=1, uploader_id=1, lien_ext=lien))
    assert needs_download(
        Musique(titre="t", organisation_id=1, uploader_id=1, lien_ext=lien, status=StatutMusique.VALIDEE)
    )


def test_organisations_du_formulaire(client):
    noms = {org["nom"] for org in client.get("/organisations/choix").json()}
    assert {"BPM", "INTv", "BDE et Listes"} <= noms  # BPM : club sans parent, absent de /parents
