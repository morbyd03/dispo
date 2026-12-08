from django import template

from planning.navigation import contexte_navigation

register = template.Library()


@register.simple_tag(takes_context=True)
def emplacement_navigation(context):
    resolution = getattr(context.get("request"), "resolver_match", None)
    route = resolution.url_name if resolution else ""
    retour_compte = context.get("retour_fiche") if route == "changer_mot_de_passe" else ""
    retour_annuaire = context.get("retour_annuaire") if route != "liste_agents" else ""
    return contexte_navigation(
        context.get("dispo_navigation"),
        retour_matrice=context.get("retour_matrice"),
        retour_annuaire=retour_annuaire,
        retour_compte=retour_compte,
        retour=context.get("retour"),
    )
