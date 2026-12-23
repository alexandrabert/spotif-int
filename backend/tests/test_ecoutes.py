"""Vues : écoutes complètes (75 % du son) de comptes MiNET, 3 par personne et par son sur 24 h."""

from datetime import timedelta

import pytest
from conftest import bearer, make_token
from sqlmodel import Session, col, delete, select

from core import db
from models.models import EcouteEnCours, ListenHistory, Musique, StatutMusique, utc_now
from services import download_queue, uploads
from tests.test_normalisation import tone

DUREE = 200.0


@pytest.fixture
def son():
    """Son validé de 200 s, supprimé après le test avec ses écoutes."""
    with Session(db.engine) as session:
        musique = Musique(titre="Son écouté", organisation_id=2, uploader_id=1,
                          status=StatutMusique.VALIDEE, audio_url="media/uploads/audio/x.mp3", duree=DUREE)
        session.add(musique)
        session.commit()
        son_id = musique.id
    yield son_id
    with Session(db.engine) as session:
        for table in (ListenHistory, EcouteEnCours):
            session.exec(delete(table).where(col(table.musique_id) == son_id))  # type: ignore[call-overload]
        session.delete(session.get(Musique, son_id))
        session.commit()


def commencer(client, son_id, headers) -> str:
    response = client.post(f"/sons/{son_id}/ecoute", headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["ticket"]


def vieillir(ticket: str, secondes: float) -> None:
    """Simule une écoute commencée il y a `secondes`."""
    with Session(db.engine) as session:
        ecoute = session.get(EcouteEnCours, ticket)
        ecoute.debut = utc_now() - timedelta(seconds=secondes)
        session.add(ecoute)
        session.commit()


def terminer(client, son_id, ticket, headers):
    return client.post(f"/sons/{son_id}/ecoute/{ticket}/fin", headers=headers)


def ecoute_complete(client, son_id, headers, secondes=DUREE):
    ticket = commencer(client, son_id, headers)
    vieillir(ticket, secondes)
    return terminer(client, son_id, ticket, headers).json()


def vues(son_id: int) -> int:
    with Session(db.engine) as session:
        return session.get(Musique, son_id).vues


def test_sans_compte_pas_de_vue(client, son):
    assert client.post(f"/sons/{son}/ecoute").status_code == 401


def test_vue_comptee_a_75_pourcent(client, son, user_headers):
    assert ecoute_complete(client, son, user_headers, secondes=0.75 * DUREE) == {"comptee": True, "vues": 1}
    assert vues(son) == 1


def test_fin_trop_rapide_pas_comptee(client, son, user_headers):
    """Sauter à la fin du son : le serveur voit que trop peu de temps s'est écoulé."""
    assert ecoute_complete(client, son, user_headers, secondes=0.7 * DUREE) == {"comptee": False, "vues": 0}
    ticket = commencer(client, son, user_headers)
    assert terminer(client, son, ticket, user_headers).json()["comptee"] is False
    assert vues(son) == 0


def test_ticket_a_usage_unique(client, son, user_headers):
    ticket = commencer(client, son, user_headers)
    vieillir(ticket, DUREE)
    assert terminer(client, son, ticket, user_headers).json()["comptee"] is True
    assert terminer(client, son, ticket, user_headers).status_code == 404
    assert vues(son) == 1


def test_maximum_3_vues_par_jour(client, son, user_headers):
    for attendu in (1, 2, 3):
        assert ecoute_complete(client, son, user_headers) == {"comptee": True, "vues": attendu}
    assert ecoute_complete(client, son, user_headers) == {"comptee": False, "vues": 3}

    # Une autre personne peut toujours compter
    autre = bearer(make_token(sub="uuid-autre", username="autre"))
    assert ecoute_complete(client, son, autre)["comptee"] is True

    # 24 h plus tard, les vues de la veille ne comptent plus dans la limite
    with Session(db.engine) as session:
        for h in session.exec(select(ListenHistory).where(ListenHistory.musique_id == son)).all():
            h.timestamp = utc_now() - timedelta(hours=25)
            session.add(h)
        session.commit()
    assert ecoute_complete(client, son, user_headers) == {"comptee": True, "vues": 5}


def test_un_seul_ticket_actif_par_personne(client, son, user_headers):
    premier = commencer(client, son, user_headers)
    vieillir(premier, DUREE)
    commencer(client, son, user_headers)  # deuxième onglet : le premier ticket est annulé
    assert terminer(client, son, premier, user_headers).status_code == 404


def test_ticket_d_une_autre_personne_ou_d_un_autre_son_refuse(client, son, user_headers):
    ticket = commencer(client, son, user_headers)
    vieillir(ticket, DUREE)
    autre = bearer(make_token(sub="uuid-autre", username="autre"))
    assert terminer(client, son, ticket, autre).status_code == 404
    assert terminer(client, son + 1000, ticket, user_headers).status_code == 404
    assert terminer(client, son, "faux-ticket", user_headers).status_code == 404
    assert vues(son) == 0


def test_son_non_valide_refuse(client, son, user_headers):
    with Session(db.engine) as session:
        musique = session.get(Musique, son)
        musique.status = StatutMusique.EN_ATTENTE
        session.add(musique)
        session.commit()
    assert client.post(f"/sons/{son}/ecoute", headers=user_headers).status_code == 404


def test_duree_inconnue_pas_de_vue(client, son, user_headers):
    """Sans durée mesurable (pas de fichier), impossible de vérifier : pas de vue."""
    with Session(db.engine) as session:
        musique = session.get(Musique, son)
        musique.duree = None
        session.add(musique)
        session.commit()
    assert ecoute_complete(client, son, user_headers, secondes=10_000)["comptee"] is False


def test_duree_mesuree_une_seule_fois(client, son, user_headers, monkeypatch):
    tone(uploads.AUDIO_DIR / "x.mp3", -20, seconds=3)
    with Session(db.engine) as session:
        musique = session.get(Musique, son)
        musique.duree = None
        session.add(musique)
        session.commit()

    mesures = []
    real_probe = download_queue.probe_duration
    monkeypatch.setattr(download_queue, "probe_duration", lambda path: mesures.append(path) or real_probe(path))

    commencer(client, son, user_headers)
    commencer(client, son, user_headers)
    assert len(mesures) == 1
    with Session(db.engine) as session:
        assert session.get(Musique, son).duree == pytest.approx(3, abs=0.2)
    # Exposée au frontend (affichage dans le lecteur sans recalcul)
    assert client.get(f"/sons/{son}").json()["duree"] == pytest.approx(3, abs=0.2)


def test_nouveau_fichier_duree_a_remesurer(client, son, admin_headers):
    upload = {"audio_file": ("nouveau.mp3", b"ID3" + b"\0" * 2000, "audio/mpeg")}
    assert client.patch(f"/sons/{son}", files=upload, headers=admin_headers).status_code == 200
    with Session(db.engine) as session:
        assert session.get(Musique, son).duree is None
