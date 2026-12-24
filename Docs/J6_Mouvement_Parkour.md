# J6 — Mouvement parkour inspiré de la vidéo de référence

**Date :** 24/12/2026  
**Référence :** `yahyaTube_pindown.io_1798063944.mp4` (60 s, 720×720, 30 i/s)  
**Assets touchés :** `UE5_Project/EPS_Game/Content/Gameplay/Cocody/BP_Heros.uasset`  
**État :** intégré, compilé et sauvegardé — modifications encore locales (pas encore commitées au moment de la rédaction)

## 1. Ce que montre la vidéo

La référence est un jeu de parkour à la troisième personne : le personnage enchaîne course rapide, sauts, appuis sur des murs verticaux ou courbes, figures aériennes et roulades. Trois principes ont été retenus pour la Semaine 1, sans chercher à copier les figures :

1. la course doit être nettement plus rapide que la marche et conserver son élan ;
2. le saut doit rester contrôlable en l'air ;
3. un mur proche doit permettre un appui/rebond pour prolonger le parcours.

## 2. Mouvement du héros (`BP_Heros`)

| Élément | Valeur / règle |
| --- | --- |
| Marche | `MaxWalkSpeed = 176 cm/s` |
| Course (Shift maintenu) | `MaxWalkSpeed = 510 cm/s` au sol, `560 cm/s` en l'air |
| Accélération | `MaxAcceleration = 1920 cm/s²` |
| Saut | `JumpZVelocity = 574 cm/s`, `GravityScale = 1.32` |
| Contrôle en l'air | `AirControl = 0.45` |
| États `Allure` | `0` repos, `1` marche (vitesse > 8), `2` course (vitesse > 240), `3` saut/chute |
| Animations associées | `A_Repos` (1.0), `A_Marche` (1.18), `A_Course` (1.58), `A_Saut` (1.25 ; 1.39 après rebond) |

### Rebond mural

Quand le héros est en l'air, qu'il n'a pas déjà utilisé son appui (`AppuiUtilise = false`) et que :

- **Espace vient d'être pressé**, ou
- **Shift est maintenu** (course d'élan),

un `SphereTraceSingle` de 104 cm (rayon 13) est lancé devant lui. Si la paroi est quasi verticale (`|normale.Z| ≤ 0.22`), le héros est propulsé par `LaunchCharacter(normale × 458 + (0,0,535))`, orienté face à l'extérieur du mur, l'animation `A_Saut` est rejouée à 1.39 et `AppuiUtilise` passe à `true`. L'appui est remis à zéro à l'atterrissage. Un seul rebond par temps de vol est donc possible, ce qui évite les rebonds infinis sur place.

## 3. Câblage corrigé

- Le graphe contenait **deux nœuds `Event Tick`**. Seul `K2Node_Event_3` est maintenant relié au système `Allure` ; `K2Node_Event_2` est débranché et commenté « doublon inactif ».
- L'ancien graphe d'animation repos/marche (`IfThenElse_0` → `PlayAnimation A_Repos`/`A_Marche`) est débranché pour éviter que deux systèmes se disputent l'animation.
- Le nouveau graphe ne relance l'animation que lors d'un **changement d'`Allure`** (comparaison `IfThenElse_4`), pas à chaque image.
- L'animation par défaut du composant squelette reste `A_Repos`, donc le héros est déjà animé au chargement.

## 4. Vérifications effectuées en Play-In-Editor

| Scénario | Résultat observé |
| --- | --- |
| Départ sans commande | `Allure=0`, `A_Repos` avance normalement, `bEnMarche` ne clignote plus |
| Avancer sans Shift | `Allure=1`, `A_Marche`, vitesse 176 cm/s |
| Shift + Z (touches envoyées à la fenêtre) | `Allure=2`, `A_Course`, `MaxWalkSpeed=510`, vitesse mesurée jusqu'à 452 cm/s puis 510 |
| Saut (`jump()`) | `Allure=3`, `A_Saut`, retombée puis retour à `Allure=1` et `A_Marche` |
| Rebond mural sur cube temporaire en PIE | `appui=False` → `True`, Y passe de −465 à −360, Z remonte à 294, puis atterrissage avec `Allure=0` |

Le rebond automatique a été validé en forçant temporairement son déclencheur booléen à `true` dans le graphe ; le câblage final a ensuite été remis sur `Shift`, recompilé et sauvegardé (`compile=True`, `save=True`). Le câblage Shift lui-même a été vérifié séparément par le test `Shift + Z` ci-dessus. Le mur de test était un cube temporaire dans la PIE : l'acteur a été détruit et la carte rechargée depuis le disque, aucune modification de `Cocody.umap` n'a été sauvegardée.

## 5. Ce qui n'est pas repris de la vidéo

Pas de **roulade/atterrissage roulé**, de **salto**, de **glissade** ni de **wall-run prolongé collé aux parois courbes** : ces mouvements demanderaient des animations dédiées et un composant de mouvement plus poussé. Le comportement actuel est un parkour « Semaine 1 » : course rapide, saut contrôlé et rebond mural automatique en course aérienne.

## 6. Contrôles à connaître

- `Z Q S D` : se déplacer
- Souris : regarder
- `Shift` : courir
- `Espace` : sauter
- `Espace` près d'un mur en l'air, ou simplement `Shift` en l'air près d'un mur : rebond mural
- `Échap` ou `P` : menu pause / reprendre
- `E` / `R` : réponses au dialogue de Kader
