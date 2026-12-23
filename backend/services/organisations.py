"""Règles de la hiérarchie des organisations (3 niveaux au maximum).

Les noms changent chaque année : les listes et mandats sont rattachés à leur association
ou à leur club, qui eux restent.

    association                  (BDE et Listes, ASINT, MiNET...)
    association › liste          liste de campagne (2 par an au BDE et à l'ASINT), avec son logo
    association › mandat         mandat de l'année, avec son logo : la liste élue (BDE, ASINT)
                                 ou le mandat d'une asso sans campagne (MiNET, BDA)
    association › club           club de l'asso (INTv, BPM, Absinthe au BDE), avec son logo
    association › club › crew    mandat annuel d'INTv (crew), sans logo
    association › club › mandat  mandat annuel des autres clubs (BPM, Absinthe), sans logo
    club                         club indépendant, avec son logo

Sans logo, c'est celui du parent qui s'affiche : l'organisation est seulement citée comme auteur.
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


def can_have_logo(type_: TypeOrganisation, parent_type: TypeOrganisation | None) -> bool:
    """Assos, clubs, listes et mandats d'asso (listes élues) ont un logo ; mandats de club et crews non."""
    if type_ == T.mandat:
        return parent_type == T.association
    return type_ != T.crew


def is_campaign_org(type_: TypeOrganisation, parent_type: TypeOrganisation | None) -> bool:
    """Liste de campagne, ou liste élue devenue le mandat de son asso (BDE, ASINT...)."""
    return type_ == T.liste or (type_ == T.mandat and parent_type == T.association)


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
