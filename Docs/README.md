# Dossier `Docs/` — Responsable : Eliel

*(Fiches techniques gameplay → **David**)*

## Index des livrables (J1 → J7)

| Jour | Document | Responsable | État |
| --- | --- | --- | --- |
| J1 | [`J1_Synopsis_Ouverture_Eliel.md`](J1_Synopsis_Ouverture_Eliel.md) | Eliel | Déposé (v0.1) |
| J1 | [`J1_VERIFICATION_TECHNIQUE.md`](J1_VERIFICATION_TECHNIQUE.md) & [`J1_David_Analyse.md`](J1_David_Analyse.md) | David | Déposé (`EPS_Game` UE 5.9 ouvert sans erreur) |
| J2 | [`J2_Architecture_Technique.md`](J2_Architecture_Technique.md) | David | Déposé |
| J3 | [`J3_Interaction_Parler.md`](J3_Interaction_Parler.md) | David | Déposé (`BP_NPC_Base` câblé & placé) |
| J4 | [Les règles de l’ouverture](J4_Regles_De_Jeu_Eliel.md) | Eliel | Proposition v0.1 pour David, horaires, argent, relations et choix |
| J4 | [`J4_Variables_Dialogue.md`](J4_Variables_Dialogue.md) | David | Mis à jour (audit `49eda30`, formule & couleurs `WBP_RelationBar` §3bis, fix `BranchE → BranchR`) |
| J5 | [Dialogues et ambiances](J5_Dialogues_Et_Ambiances_Eliel.md) | Eliel | Cinq scènes et [montage sonore de 40 s](../UE5_Project/EPS_Game/Content/Audio/J5_Eliel_Ambiances.mp3) |
| J5 | [`J5_Effets_Choix_Et_Barre.md`](J5_Effets_Choix_Et_Barre.md) | David & Eliel | Plan prêt (`+1` vert / `−1` rouge, `OnRelationChanged`, tests T1–T6) |
| J4/J5 | [Les résultats du BAC](J4_J5_Les_Resultats_Eliel.html) | Eliel | Lecture interactive hors ligne avec choix et écoute par scène |
| J4/J5 | [`J4_J5_Simulateur_RelationBar.html`](J4_J5_Simulateur_RelationBar.html) | David | Simulateur interactif hors ligne (HTML5 / WCAG 2.1 AA) |
| J5/J6 | [`J5_Preuves_Locales_Cocody.md`](J5_Preuves_Locales_Cocody.md) | Mani & David | Vérifié en PIE : parcours à pied vers Kader, dialogue E/R local, éclairage léger |
| J6 | [`J6_Mouvement_Parkour.md`](J6_Mouvement_Parkour.md) | Intégration jeu | Course, saut, rebond mural et animations validés en PIE |
| J6 | [`J6_Lycee_Moderne.md`](J6_Lycee_Moderne.md) | Art 3D & intégration | Scène Blender réelle (portail, lycée, 6 maisons, cour arborée), GLB importé et placé dans Cocody, marche testée en PIE |
| J7 | [`J7_Koleva_V7.md`](J7_Koleva_V7.md) | Art 3D | Nouvelle carte Kôléva V7 : relief Blender 3D, silhouette conservée, 8 terrasses, mesures et recherche pour la V8 |
| J7 | [`J7_Zenvora_Moto.md`](J7_Zenvora_Moto.md) | Art 3D | Moto Zenvora : modèle Blender détaillé (carrosserie, moteur, freins, suspension, graphismes), 4 rendus et GLB |
| J7 | Mini-GDD condensé (3 à 5 pages) & compte rendu de revue | Eliel | À produire après J5/J6 |

## Essayer la proposition d’Eliel

Ouvrir [Les résultats du BAC](J4_J5_Les_Resultats_Eliel.html) dans un navigateur depuis le dépôt local avec le MP3 récupéré par Git LFS. Chercher son nom, choisir **E** ou **R** et aller jusqu’au message du soir. **Recommencer** remet la session à zéro.

La lecture commence à **14 h**. La liste confirme le BAC avant le dialogue. Seule la relation avec Kader dépend de la réponse. Ces propositions sont à relire avec David avant intégration dans Unreal. Son simulateur technique garde ses réglages de test.
