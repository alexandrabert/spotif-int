"""Likes liés au compte : un seul like par personne et par son, playlist « Titres likés »."""

from sqlmodel import Session

import core.db as db
from conftest import bearer, make_token
from models.models import Musique, StatutMusique


def headers_for(name: str) -> dict:
    return bearer(make_token(sub=f"uuid-{name}", username=name))


def likes_of(son_id: int) -> int:
    with Session(db.engine) as session:
        return session.get(Musique, son_id).liked


def liked_ids(client, headers) -> list[int]:
    response = client.get("/users/me/likes", headers=headers)
    assert response.status_code == 200
    return [s["id"] for s in response.json()]


def test_like_sans_compte_401(client):
    assert client.put("/sons/3/like").status_code == 401
    assert client.delete("/sons/3/like").status_code == 401
    assert client.get("/users/me/likes").status_code == 401


def test_un_seul_like_par_personne(client):
    headers = headers_for("fan")
    avant = likes_of(3)

    premier = client.put("/sons/3/like", headers=headers)
    assert premier.status_code == 200
    assert premier.json() == {"liked": True, "likes": avant + 1}

    # Liker une 2e fois ne compte pas
    assert client.put("/sons/3/like", headers=headers).json() == {"liked": True, "likes": avant + 1}
    assert likes_of(3) == avant + 1

    # Une autre personne peut liker aussi
    assert client.put("/sons/3/like", headers=headers_for("fan2")).json()["likes"] == avant + 2


def test_like_ajoute_aux_titres_likes(client):
    headers = headers_for("collection")
    assert liked_ids(client, headers) == []

    client.put("/sons/1/like", headers=headers)
    client.put("/sons/2/like", headers=headers)
    assert liked_ids(client, headers) == [2, 1]  # le plus récent en premier
    # Chacun a sa propre playlist
    assert liked_ids(client, headers_for("quelquun-d-autre")) == []

    response = client.delete("/sons/1/like", headers=headers)
    assert response.json()["liked"] is False
    assert liked_ids(client, headers) == [2]


def test_unlike_sans_like_ne_change_rien(client):
    avant = likes_of(4)
    response = client.delete("/sons/4/like", headers=headers_for("jamais-like"))
    assert response.status_code == 200
    assert response.json() == {"liked": False, "likes": avant}


def test_son_inexistant_ou_non_publie_404(client):
    headers = headers_for("curieux")
    assert client.put("/sons/999999/like", headers=headers).status_code == 404

    with Session(db.engine) as session:
        son = Musique(titre="Pas encore validé", organisation_id=2, uploader_id=1, status=StatutMusique.EN_ATTENTE)
        session.add(son)
        session.commit()
        son_id = son.id
    assert client.put(f"/sons/{son_id}/like", headers=headers).status_code == 404


def test_son_masque_disparait_des_titres_likes(client, admin_headers):
    headers = headers_for("fidele")
    client.put("/sons/5/like", headers=headers)
    assert 5 in liked_ids(client, headers)

    client.patch("/sons/5", data={"status": "masquee"}, headers=admin_headers)
    assert 5 not in liked_ids(client, headers)
    client.patch("/sons/5", data={"status": "validee"}, headers=admin_headers)
    assert 5 in liked_ids(client, headers)


def test_suppression_de_compte_retire_ses_likes_du_compteur(client):
    headers = headers_for("depart")
    avant = likes_of(6)
    client.put("/sons/6/like", headers=headers)
    assert likes_of(6) == avant + 1

    assert client.delete("/users/me", headers=headers).status_code == 204
    assert likes_of(6) == avant


def test_titres_likes_avec_pochette(client):
    headers = headers_for("pochette")
    client.put("/sons/10/like", headers=headers)
    son = client.get("/users/me/likes", headers=headers).json()[0]
    assert son["cover"]  # logo de l'organisation si le son n'a pas de pochette
