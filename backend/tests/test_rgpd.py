"""Droit à l'effacement : DELETE /users/me."""

from sqlmodel import Session, select

import core.db as db
from conftest import bearer, make_token
from models.models import LikedMusique, Musique, Playlist, PlaylistMusique, User


def test_suppression_de_compte(client):
    headers = bearer(make_token(sub="uuid-a-supprimer", username="a-supprimer"))
    user_id = client.get("/users/current", headers=headers).json()["id"]

    with Session(db.engine) as session:
        son = session.exec(select(Musique)).first()
        assert son is not None
        son_propose = Musique(titre="Mon son", organisation_id=son.organisation_id, uploader_id=user_id)
        playlist = Playlist(nom="Ma playlist", user_id=user_id)
        session.add_all([son_propose, playlist, LikedMusique(user_id=user_id, musique_id=son.id)])
        session.commit()
        session.add(PlaylistMusique(playlist_id=playlist.id, musique_id=son.id))
        session.commit()
        son_propose_id, playlist_id = son_propose.id, playlist.id

    assert client.delete("/users/me", headers=headers).status_code == 204

    with Session(db.engine) as session:
        assert session.get(User, user_id) is None
        assert session.get(Playlist, playlist_id) is None
        assert not session.exec(select(LikedMusique).where(LikedMusique.user_id == user_id)).all()
        assert not session.exec(select(PlaylistMusique).where(PlaylistMusique.playlist_id == playlist_id)).all()
        # Le son reste en ligne, mais anonymisé
        son = session.get(Musique, son_propose_id)
        anonyme = session.get(User, son.uploader_id)
        assert anonyme.username_minet == "compte-supprime"

    # Se reconnecter recrée un compte vide
    nouveau = client.get("/users/current", headers=headers)
    assert nouveau.status_code == 200
    assert client.get("/users/me/likes", headers=headers).json() == []
    assert client.get("/playlists/list", headers=headers).json() == []
