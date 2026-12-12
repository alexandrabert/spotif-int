"""Règles de la hiérarchie des organisations (3 niveaux au maximum).

    association
    association › club
    association › liste          (listes de campagne BDE, chacune son logo ; la gagnante porte le tag « Mandat »)
    association › mandat         (pas de logo : celui de l'association s'affiche)
    association › club › crew    (crews d'INTv, sans logo)
    association › club › mandat  (pas de logo : celui du club s'affiche)
    club                         (club indépendant)
"""


from models.models import Organisation, TypeOrganisation

T = TypeOrganisation

# Types de parent autorisés pour chaque type ; None = pas de parent (organisation racine)
ALLOWED_PARENTS: dict[TypeOrganisation, set[TypeOrganisation | None]] = {
    T.association: {None},
    T.club: {None, T.association},
    T.liste: {T.association},
    T.mandat: {T.association, T.club},
    T.crew: {T.club},
}

# Types qui ont leur propre logo ; les autres sont seulement cités comme auteurs (logo du parent)
TYPES_WITH_LOGO = {T.association, T.club, T.liste}


class HierarchyError(ValueError):
    """Rattachement impossible ; le message est affichable tel quel."""


def check_hierarchy(org: Organisation, parent: Organisation | None) -> None:
    """Vérifie que `org` peut être rattachée à `parent` (None = organisation racine)."""
    parent_type = parent.type if parent else None
    if parent_type not in ALLOWED_PARENTS[org.type]:
        where = f"sous un(e) {parent_type.value}" if parent_type else "sans parent"
        raise HierarchyError(f"Un(e) {org.type.value} ne peut pas être placé(e) {where}")
    if parent is not None and org.id is not None and parent.id == org.id:
        raise HierarchyError("Une organisation ne peut pas être son propre parent")
    if org.elue and org.type != T.liste:
        raise HierarchyError("Seule une liste de campagne peut porter le tag « Mandat »")
