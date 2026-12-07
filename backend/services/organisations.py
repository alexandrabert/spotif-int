"""Règles de la hiérarchie des organisations (3 niveaux au maximum).

    association
    association › club
    association › liste          (listes de campagne BDE ; la gagnante porte le tag « Mandat »)
    association › mandat
    association › club › mandat
    club                         (club indépendant, ex. BPM)
"""

from typing import Optional

from models.models import Organisation, TypeOrganisation

T = TypeOrganisation

# Types de parent autorisés pour chaque type ; None = pas de parent (organisation racine)
ALLOWED_PARENTS: dict[TypeOrganisation, set[Optional[TypeOrganisation]]] = {
    T.association: {None},
    T.club: {None, T.association},
    T.liste: {T.association},
    T.mandat: {T.association, T.club},
}


class HierarchyError(ValueError):
    """Rattachement impossible ; le message est affichable tel quel."""


def check_hierarchy(org: Organisation, parent: Optional[Organisation]) -> None:
    """Vérifie que `org` peut être rattachée à `parent` (None = organisation racine)."""
    parent_type = parent.type if parent else None
    if parent_type not in ALLOWED_PARENTS[org.type]:
        where = f"sous un(e) {parent_type.value}" if parent_type else "sans parent"
        raise HierarchyError(f"Un(e) {org.type.value} ne peut pas être placé(e) {where}")
    if parent is not None and org.id is not None and parent.id == org.id:
        raise HierarchyError("Une organisation ne peut pas être son propre parent")
    if org.elue and org.type != T.liste:
        raise HierarchyError("Seule une liste de campagne peut porter le tag « Mandat »")
