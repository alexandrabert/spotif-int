"""Playlists personnelles et suppression d'un son par la modération."""

from sqlmodel import Session, select

import core.db as db
import services.uploads as uploads
from conftest import bearer, make_token
from models.models import LikedMusique, Musique, PlaylistMusique, StatutMusique, Vedette


def headers_for(name: str) -> dict:
    return bearer(make_token(sub=f"uuid-{name}", username=name))


def create(client, headers, nom="Soirée"):
    response = client.post("/playlists", json={"nom": nom}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def songs(client, headers, playlist_id) -> list[int]:
    response = client.get(f"/playlists/{playlist_id}/sons", headers=headers)
    assert response.status_code == 200
    return [s["id"] for s in response.json()]


def new_song(status=StatutMusique.VALIDEE, **kwargs) -> int:
    with Session(db.engine) as session:
        son = Musique(titre="Son de test", organisation_id=2, uploader_id=1, status=status, **kwargs)
        session.add(son)
        session.commit()
        return son.id


def test_playlists_reservees_aux_comptes(client):
    assert client.get("/playlists/list").status_code == 401
    assert client.post("/playlists", json={"nom": "x"}).status_code == 401


def test_creer_renommer_supprimer(client):
    headers = headers_for("dj")
    playlist = create(client, headers, "  Avant   soirée ")
    assert playlist["nom"] == "Avant soirée"  # espaces nettoyés
    assert playlist["nb_sons"] == 0

    renamed = client.patch(f"/playlists/{playlist['id']}", json={"nom": "Afterwork"}, headers=headers)
    assert renamed.json()["nom"] == "Afterwork"
    assert [p["nom"] for p in client.get("/playlists/list", headers=headers).json()] == ["Afterwork"]

    assert client.delete(f"/playlists/{playlist['id']}", headers=headers).status_code == 204
    assert client.get("/playlists/list", headers=headers).json() == []


def test_noms_invalides_ou_en_double(client):
    headers = headers_for("nommeur")
    assert client.post("/playlists", json={"nom": "   "}, headers=headers).status_code == 422
    assert client.post("/playlists", json={"nom": "x" * 61}, headers=headers).status_code == 422
    create(client, headers, "Chill")
    doublon = client.post("/playlists", json={"nom": "chill"}, headers=headers)
    assert doublon.status_code == 409
    assert "déjà" in doublon.json()["detail"]
    # Une autre personne peut utiliser le même nom
    create(client, headers_for("autre-nommeur"), "Chill")


def test_ajouter_et_retirer_des_sons(client):
    headers = headers_for("collection-pl")
    playlist = create(client, headers)
    pid = playlist["id"]

    added = client.put(f"/playlists/{pid}/sons/1", headers=headers).json()
    assert added["nb_sons"] == 1 and added["contient"] is True
    client.put(f"/playlists/{pid}/sons/1", headers=headers)  # 2e ajout : sans effet
    client.put(f"/playlists/{pid}/sons/3", headers=headers)
    assert songs(client, headers, pid) == [3, 1]  # dernier ajouté en premier

    listed = client.get("/playlists/list?son_id=3", headers=headers).json()
    assert listed[0]["contient"] is True and listed[0]["nb_sons"] == 2 and listed[0]["cover"]
    assert len(listed[0]["covers"]) == 2 and listed[0]["covers"][0] == listed[0]["cover"]  # mosaïque du profil
    assert client.get("/playlists/list?son_id=4", headers=headers).json()[0]["contient"] is False

    removed = client.delete(f"/playlists/{pid}/sons/1", headers=headers).json()
    assert removed["nb_sons"] == 1 and removed["contient"] is False
    assert songs(client, headers, pid) == [3]


def test_son_non_publie_refuse_et_masque(client, admin_headers):
    headers = headers_for("prudent")
    pid = create(client, headers)["id"]
    en_attente = new_song(status=StatutMusique.EN_ATTENTE)
    assert client.put(f"/playlists/{pid}/sons/{en_attente}", headers=headers).status_code == 404
    assert client.put(f"/playlists/{pid}/sons/999999", headers=headers).status_code == 404

    client.put(f"/playlists/{pid}/sons/7", headers=headers)
    client.patch("/sons/7", data={"status": "masquee"}, headers=admin_headers)
    assert songs(client, headers, pid) == []
    client.patch("/sons/7", data={"status": "validee"}, headers=admin_headers)
    assert songs(client, headers, pid) == [7]


def test_playlist_d_un_autre_introuvable(client):
    owner = headers_for("proprio")
    pid = create(client, owner)["id"]
    intrus = headers_for("intrus")
    assert client.get(f"/playlists/{pid}/sons", headers=intrus).status_code == 404
    assert client.patch(f"/playlists/{pid}", json={"nom": "pwned"}, headers=intrus).status_code == 404
    assert client.put(f"/playlists/{pid}/sons/1", headers=intrus).status_code == 404
    assert client.delete(f"/playlists/{pid}", headers=intrus).status_code == 404
    assert client.get("/playlists/list", headers=owner).json()[0]["nom"] == "Soirée"


# --- Suppression d'un son (modération) ---


def test_suppression_reservee_aux_admins(client, user_headers):
    son_id = new_song()
    assert client.delete(f"/sons/{son_id}").status_code == 401
    assert client.delete(f"/sons/{son_id}", headers=user_headers).status_code == 403
    assert client.get(f"/sons/{son_id}").status_code == 200


def test_suppression_efface_son_liens_et_fichiers(client, admin_headers, tmp_path):
    uploads.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    uploads.COVER_DIR.mkdir(parents=True, exist_ok=True)
    (uploads.AUDIO_DIR / "a-supprimer.mp3").write_bytes(b"ID3")
    (uploads.COVER_DIR / "a-supprimer.webp").write_bytes(b"RIFF")
    son_id = new_song(audio_url="media/uploads/audio/a-supprimer.mp3", cover="media/uploads/covers/a-supprimer.webp")

    fan = headers_for("fan-supprime")
    client.put(f"/sons/{son_id}/like", headers=fan)
    pid = create(client, fan)["id"]
    client.put(f"/playlists/{pid}/sons/{son_id}", headers=fan)
    with Session(db.engine) as session:
        session.add(Vedette(musique_id=son_id))
        session.commit()

    assert client.delete(f"/sons/{son_id}", headers=admin_headers).status_code == 204
    assert client.delete(f"/sons/{son_id}", headers=admin_headers).status_code == 404
    assert client.get(f"/sons/{son_id}", headers=admin_headers).status_code == 404
    assert not (uploads.AUDIO_DIR / "a-supprimer.mp3").exists()
    assert not (uploads.COVER_DIR / "a-supprimer.webp").exists()
    assert client.get("/users/me/likes", headers=fan).json() == []
    assert songs(client, fan, pid) == []
    with Session(db.engine) as session:
        for table in (LikedMusique, PlaylistMusique, Vedette):
            assert session.exec(select(table).where(table.musique_id == son_id)).first() is None


def test_suppression_garde_les_fichiers_partages_et_de_demo(client, admin_headers):
    uploads.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    (uploads.AUDIO_DIR / "partage.mp3").write_bytes(b"ID3")
    premier = new_song(audio_url="media/uploads/audio/partage.mp3")
    new_song(audio_url="media/uploads/audio/partage.mp3")
    demo = new_song(audio_url="media/seeds/audio/26bpm.mp3", cover="/logos/bpm.png")

    client.delete(f"/sons/{premier}", headers=admin_headers)
    assert (uploads.AUDIO_DIR / "partage.mp3").exists()  # encore utilisé par l'autre son
    client.delete(f"/sons/{demo}", headers=admin_headers)
    assert (db.BASE_DIR / "media/seeds/audio/26bpm.mp3").exists()
