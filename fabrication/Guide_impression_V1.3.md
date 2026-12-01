# Guide d'impression de la V1.3

Un fichier STL par pièce imprimée, rangé par sous-ensemble dans `STL/`. Les pièces sont ramenées à l'origine ; l'orientation se choisit dans le trancheur (conseils ci-dessous). Masses : volume CAO × densité, à 50 % de matière pour les profils A, C, D, E et pleines pour les dentures (B) et le TPU (F). Réglages inspirés de ceux publiés pour le SO-ARM102 (Robonine), à valider sur une première impression.

## Profils de réglage

| Profil | Usage | Matière | Couche | Parois | Dessus / dessous | Remplissage | Remarque |
|---|---|---|---|---|---|---|---|
| **A** | Porteur PET-CF | PET-CF (Fiberon PET-CF17 ou équivalent) | 0,20 mm | 6 | 6 / 6 | 30 % cubique | Recuit conseillé 1 h à 65-70 °C (fluage divisé par 10 dans les essais du SO-ARM102), sauf pièces exposées aux chocs. |
| **B** | Denture et came | PET-CF | 0,16 mm | 4 | 5 / 5 | 100 % | Pignons, crémaillères, cames, mors : remplissage plein, comme conseillé pour la pince du SO-ARM102. |
| **C** | Coque PETG | PETG gris clair (proche RAL 7035) | 0,20 mm | 4 | 4 / 4 | 25 % gyroïde | Coques porteuses visibles : face de jointure à plat sur le plateau. |
| **D** | Carter PLA mat | PLA mat gris clair | 0,20 mm | 3 | 4 / 4 | 15 % gyroïde | Carters, capots, trappes, repères : pièces d'aspect. |
| **E** | Bras maître PLA | PLA | 0,20 mm | 3 | 4 / 4 | 15 % gyroïde | Le bras maître ne porte rien : léger et rapide à imprimer. |
| **F** | Souple TPU | TPU 95A | 0,20 mm | 3 | 3 / 3 | 100 % | Patins de mors, embout, patins antidérapants. |

## Filament

| Matière | Pièces | Masse CAO | Avec 30 % de marge |
|---|---|---|---|
| PET-CF | 25 | 323 g | 420 g |
| PETG | 22 | 1242 g | 1615 g |
| PLA | 41 | 961 g | 1249 g |
| TPU 95A | 9 | 8 g | 10 g |

## Conseils d'orientation

- **Demi-coques de tourelle, de bras et d'avant-bras** : face de jointure à plat sur le plateau, supports arborescents dans la coque.
- **Arbres creux et plateau de tourelle** : axe vertical, bride ou plateau en bas.
- **Pignons, poulies, disque à cames** : à plat, denture verticale (aucun support).
- **Mors de verrou et mors de pince** : couchés sur leur grande face, la pointe à 45° vers le haut.
- **Plaques outils** : face de couplage sur le plateau (planéité de la face d'appui du changeur).
- **Corps de pince et boîtier du changeur** : ouverture vers le haut, supports dans les logements de servo.
- **Pièces longues** : lignes de couche dans le sens de la longueur, comme conseillé pour le SO-ARM102.

## Liste des pièces

| Sous-ensemble | Repère | Pièce | Matière | Profil | Encombrement (mm) | Masse (g) | Fichier |
|---|---|---|---|---|---|---|---|
| Embase | 1.9 | Patin 1 | TPU 95A | F | 20 × 20 × 4 | 2 | `STL/01 Embase/1.9 Patin 1.stl` |
| Embase | 1.9 | Patin 2 | TPU 95A | F | 20 × 20 × 4 | 2 | `STL/01 Embase/1.9 Patin 2.stl` |
| Embase | 1.9 | Patin 3 | TPU 95A | F | 20 × 20 × 4 | 2 | `STL/01 Embase/1.9 Patin 3.stl` |
| Embase | 1.9 | Patin 4 | TPU 95A | F | 20 × 20 × 4 | 2 | `STL/01 Embase/1.9 Patin 4.stl` |
| Embase | 1.1 | Embase - fond | PETG | C | 140 × 140 × 3 | 38 | `STL/01 Embase/1.1 Embase - fond.stl` |
| Embase | 1.2 | Embase - capot | PETG | C | 143 × 143 × 61 | 92 | `STL/01 Embase/1.2 Embase - capot.stl` |
| Embase | 1.3 | Pignon J1 (40 dents) | PET-CF | B | 42 × 42 × 6 | 10 | `STL/01 Embase/1.3 Pignon J1 (40 dents).stl` |
| Tourelle | 2.1 | Tourelle - arbre creux | PET-CF | A | 124 × 124 × 66 | 78 | `STL/02 Tourelle/2.1 Tourelle - arbre creux.stl` |
| Tourelle | 2.2 | Tourelle - demi-coque côté courroie | PETG | C | 108 × 38 × 162 | 61 | `STL/02 Tourelle/2.2 Tourelle - demi-coque côté courroie.stl` |
| Tourelle | 2.2 | Tourelle - demi-coque côté bras | PETG | C | 108 × 38 × 162 | 60 | `STL/02 Tourelle/2.2 Tourelle - demi-coque côté bras.stl` |
| Tourelle | 2.4 | Poulie J2 20 dents | PET-CF | B | 17 × 7 × 17 | 1 | `STL/02 Tourelle/2.4 Poulie J2 20 dents.stl` |
| Tourelle | 2.3 | Carter de courroie J2 | PLA | D | 56 × 12 × 102 | 8 | `STL/02 Tourelle/2.3 Carter de courroie J2.stl` |
| Tourelle | 2.5 | Compensateur - corps | PET-CF | A | 14 × 14 × 50 | 4 | `STL/02 Tourelle/2.5 Compensateur - corps.stl` |
| Tourelle | 2.6 | Compensateur - tige | PET-CF | A | 10 × 14 × 35 | 1 | `STL/02 Tourelle/2.6 Compensateur - tige.stl` |
| Bras | 3.1 | Bras - arbre J2 | PET-CF | A | 52 × 94 × 65 | 30 | `STL/03 Bras/3.1 Bras - arbre J2.stl` |
| Bras | 3.2 | Bras - demi-coque intérieure | PETG | C | 95 × 31 × 267 | 62 | `STL/03 Bras/3.2 Bras - demi-coque intérieure.stl` |
| Bras | 3.2 | Bras - demi-coque extérieure | PETG | C | 95 × 22 × 267 | 60 | `STL/03 Bras/3.2 Bras - demi-coque extérieure.stl` |
| Bras | 3.5 | Poulie J3 20 dents | PET-CF | B | 17 × 7 × 17 | 1 | `STL/03 Bras/3.5 Poulie J3 20 dents.stl` |
| Bras | 3.3 | Carter de courroie J3 | PLA | D | 53 × 14 × 156 | 12 | `STL/03 Bras/3.3 Carter de courroie J3.stl` |
| Bras | 3.4 | Capot d'axe J2 | PLA | D | 65 × 4 × 65 | 7 | `STL/03 Bras/3.4 Capot d'axe J2.stl` |
| Avant-bras | 4.1 | Avant-bras - arbre J3 | PET-CF | A | 52 × 74 × 52 | 36 | `STL/04 Avant-bras/4.1 Avant-bras - arbre J3.stl` |
| Avant-bras | 4.2 | Avant-bras - demi-coque gauche | PETG | C | 243 × 22 × 73 | 43 | `STL/04 Avant-bras/4.2 Avant-bras - demi-coque gauche.stl` |
| Avant-bras | 4.2 | Avant-bras - demi-coque droite | PETG | C | 243 × 35 × 73 | 44 | `STL/04 Avant-bras/4.2 Avant-bras - demi-coque droite.stl` |
| Poignet et changeur | 5.1 | Poignet - corps | PETG | C | 100 × 78 × 81 | 107 | `STL/05 Poignet et changeur/5.1 Poignet - corps.stl` |
| Poignet et changeur | 5.2 | Poignet - trappe | PLA | D | 30 × 21 × 4 | 2 | `STL/05 Poignet et changeur/5.2 Poignet - trappe.stl` |
| Poignet et changeur | 5.4 | Rotor J5 - boîtier du changeur | PETG | C | 48 × 92 × 92 | 62 | `STL/05 Poignet et changeur/5.4 Rotor J5 - boîtier du changeur.stl` |
| Poignet et changeur | 5.6 | Pignon de verrou | PET-CF | B | 26 × 26 × 6 | 3 | `STL/05 Poignet et changeur/5.6 Pignon de verrou.stl` |
| Poignet et changeur | 5.7 | Disque à cames | PET-CF | B | 5 × 63 × 63 | 11 | `STL/05 Poignet et changeur/5.7 Disque à cames.stl` |
| Poignet et changeur | 5.8 | Mors de verrou 1 | PET-CF | B | 8 × 6 × 16 | 1 | `STL/05 Poignet et changeur/5.8 Mors de verrou 1.stl` |
| Poignet et changeur | 5.8 | Mors de verrou 2 | PET-CF | B | 8 × 17 × 13 | 1 | `STL/05 Poignet et changeur/5.8 Mors de verrou 2.stl` |
| Poignet et changeur | 5.8 | Mors de verrou 3 | PET-CF | B | 8 × 17 × 13 | 1 | `STL/05 Poignet et changeur/5.8 Mors de verrou 3.stl` |
| Pince 1 et ratelier | 6.1 | T1 Plaque outil | PET-CF | A | 21 × 60 × 60 | 28 | `STL/06 Pince 1 et ratelier/6.1 T1 Plaque outil.stl` |
| Pince 1 et ratelier | 6.2 | T1 Corps de pince | PETG | C | 38 × 57 × 86 | 21 | `STL/06 Pince 1 et ratelier/6.2 T1 Corps de pince.stl` |
| Pince 1 et ratelier | 6.3 | T1 Pignon de pince | PET-CF | B | 14 × 5 × 14 | 1 | `STL/06 Pince 1 et ratelier/6.3 T1 Pignon de pince.stl` |
| Pince 1 et ratelier | 6.4 | T1 Mors A | PET-CF | B | 38 × 50 × 29 | 6 | `STL/06 Pince 1 et ratelier/6.4 T1 Mors A.stl` |
| Pince 1 et ratelier | 6.6 | T1 Patin A | TPU 95A | F | 20 × 16 × 1 | 0 | `STL/06 Pince 1 et ratelier/6.6 T1 Patin A.stl` |
| Pince 1 et ratelier | 6.4 | T1 Mors B | PET-CF | B | 52 × 50 × 48 | 8 | `STL/06 Pince 1 et ratelier/6.4 T1 Mors B.stl` |
| Pince 1 et ratelier | 6.6 | T1 Patin B | TPU 95A | F | 20 × 16 × 1 | 0 | `STL/06 Pince 1 et ratelier/6.6 T1 Patin B.stl` |
| Pince 1 et ratelier | 7.1 | Fourche râtelier 1 | PET-CF | A | 139 × 132 × 2 | 10 | `STL/06 Pince 1 et ratelier/7.1 Fourche râtelier 1.stl` |
| Pince 1 et ratelier | 7.2 | Potence râtelier 1 | PETG | C | 82 × 96 × 125 | 91 | `STL/06 Pince 1 et ratelier/7.2 Potence râtelier 1.stl` |
| Pince 1 et ratelier |  | Repère râtelier 1 | PLA | D | 26 × 29 × 1 | 0 | `STL/06 Pince 1 et ratelier/Repère râtelier 1.stl` |
| Pince a mors larges et ratelier | 6.1 | T2 Plaque outil | PET-CF | A | 79 × 79 × 21 | 28 | `STL/07 Pince a mors larges et ratelier/6.1 T2 Plaque outil.stl` |
| Pince a mors larges et ratelier | 6.2 | T2 Corps de pince | PETG | C | 90 × 100 × 38 | 21 | `STL/07 Pince a mors larges et ratelier/6.2 T2 Corps de pince.stl` |
| Pince a mors larges et ratelier | 6.3 | T2 Pignon de pince | PET-CF | B | 12 × 14 × 14 | 1 | `STL/07 Pince a mors larges et ratelier/6.3 T2 Pignon de pince.stl` |
| Pince a mors larges et ratelier | 6.4 | T2 Mors A | PET-CF | B | 45 × 51 × 48 | 8 | `STL/07 Pince a mors larges et ratelier/6.4 T2 Mors A.stl` |
| Pince a mors larges et ratelier | 6.6 | T2 Patin A | TPU 95A | F | 14 × 9 × 20 | 0 | `STL/07 Pince a mors larges et ratelier/6.6 T2 Patin A.stl` |
| Pince a mors larges et ratelier | 6.4 | T2 Mors B | PET-CF | B | 67 × 44 × 62 | 10 | `STL/07 Pince a mors larges et ratelier/6.4 T2 Mors B.stl` |
| Pince a mors larges et ratelier | 6.6 | T2 Patin B | TPU 95A | F | 14 × 9 × 20 | 0 | `STL/07 Pince a mors larges et ratelier/6.6 T2 Patin B.stl` |
| Pince a mors larges et ratelier | 7.1 | Fourche râtelier 2 | PET-CF | A | 133 × 140 × 2 | 10 | `STL/07 Pince a mors larges et ratelier/7.1 Fourche râtelier 2.stl` |
| Pince a mors larges et ratelier | 7.2 | Potence râtelier 2 | PETG | C | 96 × 83 × 125 | 91 | `STL/07 Pince a mors larges et ratelier/7.2 Potence râtelier 2.stl` |
| Pince a mors larges et ratelier |  | Repère râtelier 2 | PLA | D | 29 × 26 × 1 | 0 | `STL/07 Pince a mors larges et ratelier/Repère râtelier 2.stl` |
| Poussoir et ratelier | 6.1 | T3 Plaque outil | PET-CF | A | 66 × 66 × 21 | 28 | `STL/08 Poussoir et ratelier/6.1 T3 Plaque outil.stl` |
| Poussoir et ratelier | 6.5 | T3 Poussoir | PETG | C | 32 × 32 × 62 | 11 | `STL/08 Poussoir et ratelier/6.5 T3 Poussoir.stl` |
| Poussoir et ratelier | 6.7 | T3 Embout | TPU 95A | F | 14 × 14 × 4 | 1 | `STL/08 Poussoir et ratelier/6.7 T3 Embout.stl` |
| Poussoir et ratelier | 7.1 | Fourche râtelier 3 | PET-CF | A | 103 × 121 × 2 | 10 | `STL/08 Poussoir et ratelier/7.1 Fourche râtelier 3.stl` |
| Poussoir et ratelier | 7.2 | Potence râtelier 3 | PETG | C | 95 × 56 × 125 | 91 | `STL/08 Poussoir et ratelier/7.2 Potence râtelier 3.stl` |
| Poussoir et ratelier |  | Repère râtelier 3 | PLA | D | 26 × 19 × 1 | 0 | `STL/08 Poussoir et ratelier/Repère râtelier 3.stl` |
| Bras maitre | 8.1 | Maître - embase | PLA | E | 92 × 92 × 40 | 196 | `STL/09 Bras maitre/8.1 Maître - embase.stl` |
| Bras maitre | 8.2 | Maître - tourelle | PLA | E | 72 × 72 × 96 | 138 | `STL/09 Bras maitre/8.2 Maître - tourelle.stl` |
| Bras maitre | 8.3 | Maître - bras | PLA | E | 56 × 20 × 160 | 85 | `STL/09 Bras maitre/8.3 Maître - bras.stl` |
| Bras maitre | 8.4 | Maître - avant-bras | PLA | E | 147 × 37 × 45 | 85 | `STL/09 Bras maitre/8.4 Maître - avant-bras.stl` |
| Bras maitre | 8.5 | Maître - poignet | PLA | E | 45 × 41 × 30 | 14 | `STL/09 Bras maitre/8.5 Maître - poignet.stl` |
| Bras maitre | 8.6 | Maître - poignée | PLA | E | 56 × 28 × 38 | 14 | `STL/09 Bras maitre/8.6 Maître - poignée.stl` |
| Bras maitre | 8.7 | Maître - gâchette | PLA | E | 33 × 6 × 10 | 1 | `STL/09 Bras maitre/8.7 Maître - gâchette.stl` |
| Cellule | 2.5 | Flasque convoyeur extérieur | PETG | C | 328 × 52 × 60 | 74 | `STL/10 Cellule/2.5 Flasque convoyeur extérieur.stl` |
| Cellule | 2.6 | Guide de centrage extérieur | PLA | D | 229 × 51 × 7 | 15 | `STL/10 Cellule/2.6 Guide de centrage extérieur.stl` |
| Cellule | 2.7 | Équerre extérieur y10 | PLA | D | 22 × 19 × 25 | 2 | `STL/10 Cellule/2.7 Équerre extérieur y10.stl` |
| Cellule | 2.7 | Équerre extérieur y180 | PLA | D | 22 × 19 × 25 | 2 | `STL/10 Cellule/2.7 Équerre extérieur y180.stl` |
| Cellule | 2.8 | Butée de tendeur extérieur | PLA | D | 13 × 10 × 16 | 1 | `STL/10 Cellule/2.8 Butée de tendeur extérieur.stl` |
| Cellule | 2.5 | Flasque convoyeur côté robot | PETG | C | 328 × 52 × 60 | 74 | `STL/10 Cellule/2.5 Flasque convoyeur côté robot.stl` |
| Cellule | 2.6 | Guide de centrage côté robot | PLA | D | 230 × 44 × 7 | 15 | `STL/10 Cellule/2.6 Guide de centrage côté robot.stl` |
| Cellule | 2.7 | Équerre côté robot y10 | PLA | D | 22 × 19 × 25 | 2 | `STL/10 Cellule/2.7 Équerre côté robot y10.stl` |
| Cellule | 2.7 | Équerre côté robot y180 | PLA | D | 22 × 19 × 25 | 2 | `STL/10 Cellule/2.7 Équerre côté robot y180.stl` |
| Cellule | 2.8 | Butée de tendeur côté robot | PLA | D | 13 × 10 × 16 | 1 | `STL/10 Cellule/2.8 Butée de tendeur côté robot.stl` |
| Cellule | 2.1 | Rouleau d'entraînement | PLA | D | 51 × 60 × 44 | 37 | `STL/10 Cellule/2.1 Rouleau d'entraînement.stl` |
| Cellule | 2.2 | Rouleau tendeur | PLA | D | 51 × 60 × 44 | 34 | `STL/10 Cellule/2.2 Rouleau tendeur.stl` |
| Cellule | 2.9 | Sole de glissement | PETG | C | 238 × 92 × 3 | 28 | `STL/10 Cellule/2.9 Sole de glissement.stl` |
| Cellule | 2.10 | Traverse y90 | PLA | D | 24 × 62 × 32 | 19 | `STL/10 Cellule/2.10 Traverse y90.stl` |
| Cellule | 2.10 | Traverse y175 | PLA | D | 24 × 62 × 32 | 19 | `STL/10 Cellule/2.10 Traverse y175.stl` |
| Cellule | 2.11 | Support lecteur RFID | PLA | D | 76 × 69 × 6 | 11 | `STL/10 Cellule/2.11 Support lecteur RFID.stl` |
| Cellule | 2.12 | Support capteur IR | PLA | D | 22 × 19 × 38 | 6 | `STL/10 Cellule/2.12 Support capteur IR.stl` |
| Cellule | 4.1 | Bac jaune | PETG | C | 119 × 119 × 40 | 37 | `STL/10 Cellule/4.1 Bac jaune.stl` |
| Cellule |  | Étiquette bac jaune | PLA | D | 42 × 43 × 16 | 0 | `STL/10 Cellule/Étiquette bac jaune.stl` |
| Cellule | 4.2 | Pièce jaune 1 | PLA | D | 42 × 42 × 25 | 14 | `STL/10 Cellule/4.2 Pièce jaune 1.stl` |
| Cellule | 4.2 | Pièce jaune 2 | PLA | D | 38 × 38 × 25 | 14 | `STL/10 Cellule/4.2 Pièce jaune 2.stl` |
| Cellule | 4.1 | Bac rouge | PETG | C | 107 × 107 × 40 | 37 | `STL/10 Cellule/4.1 Bac rouge.stl` |
| Cellule |  | Étiquette bac rouge | PLA | D | 20 × 57 × 16 | 0 | `STL/10 Cellule/Étiquette bac rouge.stl` |
| Cellule | 4.2 | Pièce rouge 1 | PLA | D | 41 × 41 × 25 | 14 | `STL/10 Cellule/4.2 Pièce rouge 1.stl` |
| Cellule | 4.2 | Pièce rouge 2 | PLA | D | 33 × 33 × 25 | 14 | `STL/10 Cellule/4.2 Pièce rouge 2.stl` |
| Cellule | 4.1 | Bac bleu | PETG | C | 92 × 92 × 40 | 37 | `STL/10 Cellule/4.1 Bac bleu.stl` |
| Cellule |  | Étiquette bac bleu | PLA | D | 7 × 60 × 16 | 0 | `STL/10 Cellule/Étiquette bac bleu.stl` |
| Cellule | 4.2 | Pièce bleu 1 | PLA | D | 33 × 33 × 25 | 14 | `STL/10 Cellule/4.2 Pièce bleu 1.stl` |
| Cellule | 4.2 | Pièce bleu 2 | PLA | D | 41 × 41 × 25 | 14 | `STL/10 Cellule/4.2 Pièce bleu 2.stl` |
| Cellule | 4.2 | Pièce cycle | PLA | D | 34 × 34 × 25 | 14 | `STL/10 Cellule/4.2 Pièce cycle.stl` |
| Cellule | 4.2 | Pièce en attente 1 | PLA | D | 34 × 34 × 25 | 14 | `STL/10 Cellule/4.2 Pièce en attente 1.stl` |
| Cellule | 4.2 | Pièce en attente 2 | PLA | D | 34 × 34 × 25 | 14 | `STL/10 Cellule/4.2 Pièce en attente 2.stl` |
| Cellule | 5.1 | Boîtier de pupitre | PLA | D | 200 × 100 × 60 | 113 | `STL/10 Cellule/5.1 Boîtier de pupitre.stl` |
