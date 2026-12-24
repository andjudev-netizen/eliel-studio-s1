# Jour 4 · Les règles de l’ouverture

*Eliel Poster Studio · Conception de jeu · Eliel avec David · Version de travail 0.1*

**Le joueur vient de décrocher son BAC.** À côté de lui, Kader cherche encore son numéro. Le premier choix porte sur l’attention qu’on accorde à son ami au moment où on a soi-même envie de crier de joie.

## Ce que le jeu retient

Pour cette ouverture, `BP_GameState_S1` conserve les valeurs pendant la session. Le dialogue les modifie et l’interface les affiche. Une nouvelle partie remet les valeurs à leur état initial.

| Variable | Au départ | Règle proposée pour la scène |
| --- | --- | --- |
| `TempsHeureJeu` | 14 h | Le scénario fixe l’heure d’arrivée au lycée. L’horloge libre reprend après l’introduction. |
| `Argent` | 3 000 FCFA | Entier. Débiter une seule fois, après confirmation et seulement si le solde suffit. |
| `Relation_Ami` | 0 | Kader KONE. Une réponse donne +1 ou −1. Le lien reste entre −3 et +3. |
| `Relation_Mere` | 0 | Même échelle, indépendante de Kader. L’appel et les deux options du soir la laissent à 0. |
| `bChoixBACReussi` | `false` | Passe à `true` dès la lecture de la mention « Admis ». Les deux réponses la conservent. |
| `bChoixSortie` | `false` | Lire cette valeur uniquement après confirmation du soir. Sortir vaut `true`, rester vaut `false`. |

## Quelle heure est-il à l’écran ?

**Dans les quinze minutes du récit**, la scène commande l’heure. La cour ouvre à 14 h, l’appel suit à 14 h 03, le trajet commence à 14 h 04 et la fête à 14 h 09. À la minute 14, une ellipse amène le joueur dans sa chambre vers 18 h 30. Lire lentement ne fait manquer aucun événement.

**En jeu libre**, une journée dure 45 minutes réelles. Toutes les 112,5 secondes, l’heure avance d’une unité et revient à 0 après 24 h. Le test technique de David conserve son départ à 8 h. Suspendre cette avance pendant les scènes minutées évite de compter deux fois le temps.

## Combien coûte le détour ?

Chez Mariam, une petite bouteille d’eau coûte **200 FCFA** pour l’essai. L’achat laisse **2 800 FCFA**. Continuer sa route laisse **3 000 FCFA**. Dans les deux cas, le prochain objectif reste de rentrer chez soi.

`TrySpendArgent` refuse tout montant nul, négatif, non entier ou supérieur au solde. Dépenser exactement le solde est permis. En cas de refus, conserver le solde, ne rien remettre et permettre de repartir.

---

# Un choix, deux réactions

*Scène 1 · Devant les listes · Kader et le héros*

**Kader** replie le coin de sa convocation. « Mon frère, tu as eu ! Moi, je vois pas mon numéro… Regarde un peu pour moi. »

| Touche | Le joueur répond | Réaction de Kader | Effet depuis 0 |
| --- | --- | --- | --- |
| **E** | « Passe ta convocation. On va regarder à deux. » | Il la lui tend. « Tiens. Lis doucement, hein. » | **+1** · vert · 67 % |
| **R** | « Ah, cherche toi-même, Kader. Moi, j’ai eu ! » | Il se rapproche du panneau. « Pardon, pousse un peu alors. » | **−1** · rouge · 33 % |

La réponse R écarte Kader au moment où il demande de l’aide. L’ancien « Pas encore vu… » était une simple hésitation. Si cette phrase revient ailleurs, elle reste neutre. Kader n’a pas obtenu son BAC. Il prend lui-même l’initiative de contacter le groupe le soir, quel que soit le choix.

## Appliquer la réponse une seule fois

1. La liste confirme la réussite **avant** l’échange. À défaut de panneau dans le test, reproduire cette confirmation à l’entrée de la scène, avant E et R.
2. Afficher les choix au joueur présent si `bChoixFait` est faux. Sortir de la zone sans répondre ferme le dialogue et permet de revenir sans pénalité.
3. Au premier appui, verrouiller l’échange avec `bChoixFait`, masquer les choix et appliquer un seul `AddRelationAmi`. Si E et R arrivent ensemble, E a priorité.
4. Borner la valeur, puis signaler le changement via `OnRelationChanged`. La barre affiche le score et le pourcentage `(score + 3) / 6 × 100`. À 0, elle est jaune à 50 %.
5. L’appel de maman suit dans les deux cas. Le soir, l’étape du récit distingue « en attente » de « rester ». Après la réponse, afficher la destination et clore la séquence.

## Essais à faire ensemble

| Action | Résultat attendu |
| --- | --- |
| Choisir E, revenir devant le panneau | Kader reste à +1. La réussite est acquise et l’appel ne se répète pas. |
| Recommencer, choisir R | Kader passe à −1. Le héros reste admis et reçoit l’invitation du groupe. |
| Dépasser les bornes de la relation | Arrêt à +3 (100 %) ou −3 (0 %). Le score reste lisible même barre vide. |
| Tenter de payer 4 000 FCFA avec 3 000 | Achat refusé. Il reste 3 000 FCFA et le retour est accessible. |
| Sortir puis, sur un autre essai, rester | Deux fins distinctes. Aucun retrait automatique d’argent ni de point avec maman. |

**À relire avec David** · Ces règles précisent sa [fiche J4](J4_Variables_Dialogue.md) et son [plan J5](J5_Effets_Choix_Et_Barre.md). La [lecture interactive](J4_J5_Les_Resultats_Eliel.html) illustre le scénario. Les essais dans Unreal restent à faire.
