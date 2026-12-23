"""J4 autres variables (David): Argent, Relation_Ami, Relation_Mere, bChoixBACReussi, bChoixSortie.

Ajoutees le 23/12/2026 sur demande expresse, dans BP_GameState_S1 existant
(TempsHeureJeu conservee). Valeurs : Argent=3000 au depart du personnage,
relations=0, choix=false.
Les regles d'effet (seuils, malus/bonus) restent celles proposees dans
Docs/J4_Variables_Dialogue.md, a valider par Eliel en revue.
A executer via UnrealEditor-Cmd (copie temporaire, chemin sans espaces),
editeur GUI ferme (verrou projet).
"""
import unreal

BEL = unreal.BlueprintEditorLibrary
ELIB = unreal.EditorAssetLibrary


def log(m):
    unreal.log_warning("EPS_J4VARS " + m)


gs = ELIB.load_asset("/Game/Gameplay/BP_GameState_S1")
assert gs is not None, "BP_GameState_S1 introuvable - lancer d'abord ue5_j4_temps.py"
mine = BEL.list_member_variable_names(gs)
log("variables avant=" + str([v for v in mine if not v.startswith("/Script")]))
for vname, cat in (("Argent", "Integer"), ("Relation_Ami", "Integer"), ("Relation_Mere", "Integer"), ("bChoixBACReussi", "Boolean"), ("bChoixSortie", "Boolean")):
    if vname in mine:
        log("exists: " + vname)
    else:
        log("add " + vname + " -> " + str(BEL.add_member_variable(gs, vname, BEL.pin_type_from_text(cat))))
log("compile -> " + str(BEL.compile_blueprint(gs)))
cdo = BEL.generated_class(gs).get_default_object()
for prop, val in (("argent", 3000), ("relation_ami", 0), ("relation_mere", 0)):
    cdo.set_editor_property(prop, val)
    log("default " + prop + "=" + str(cdo.get_editor_property(prop)))
for prop in ("b_choix_bac_reussi", "b_choix_sortie"):
    try:
        cdo.set_editor_property(prop, False)
        log("default " + prop + "=" + str(cdo.get_editor_property(prop)))
    except Exception as e:
        log("default " + prop + " WARN (defaut false deja): " + str(e)[:120])
ELIB.save_asset("/Game/Gameplay/BP_GameState_S1", only_if_is_dirty=False)
vars_propres = [v for v in BEL.list_member_variable_names(gs) if not v.startswith("/Script")]
log("variables finales=" + str(vars_propres))
log("saved DONE")
