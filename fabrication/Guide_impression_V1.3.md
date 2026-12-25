# Guide d'impression de la V1.3

*Mis à jour le 25/12/2026.*

**En bref**

- **123 pièces à imprimer, toutes en PLA** : environ 3,2 kg avec les supports, et 80 heures sur une Bambu Lab P1S. Prévoir 4 bobines de 1 kg.
- **9 petites pièces souples** ne s'impriment pas : on les découpe dans du caoutchouc. Leur STL donne la forme.
- Les 132 STL sont dans [`STL/`](STL/), un dossier par sous-ensemble. Ils sont ramenés à l'origine mais **pas encore posés pour l'impression** : la bonne pose de chaque pièce est dessinée plus bas.
- Aucun insert à chaud : des écrous M3 glissés dans des fentes, et des vis taraudées directement dans des trous de Ø2,5.

Ces réglages ont été essayés sur une Bambu Lab P1S avec du Bambu PLA Basic noir. Les 123 pièces ont été tranchées dans les poses ci-dessous sans aucun avertissement de Bambu Studio. Au 25/12/2026, 37 sont imprimées. **Aucune n'est encore montée.**

## Mesurer avant d'imprimer

Les logements sont dessinés aux cotes des composants. Mesurer d'abord les vrais : deux copies d'un même modèle n'ont pas toujours les mêmes cotes.

**Servo MG996R** (le plus important : 8 dans le robot)

| Cote | Prévu | Accepté |
|---|---|---|
| Du dessous des oreilles au bout de l'arbre | 16,3 mm | 16,0 à 16,7 mm |
| Du bas du boîtier au dessous des oreilles | 26,6 mm | 27,2 mm au plus |
| Longueur de la cannelure | 4,2 mm | 3,9 mm au moins |
| Ø extérieur de la cannelure | 5,7 à 5,9 mm | les moyeux sont alésés à Ø5,6 : la cannelure y taille ses dents |
| Palonnier rond du servo J4 | 4 trous de Ø1,8 à 90° | entre 6,5 et 10 mm du centre |

- Si l'une des deux premières cotes sort des limites, changer dans `cao/gen_v13.py` `STD["ear_z"]` (la deuxième cote) et `STD["tip"]` (la somme des deux), puis régénérer les STL.
- La cale 5.10 dépend de la première cote : son épaisseur est de 17,6 mm moins cette cote, soit 1,3 mm pour 16,3 mm.

**Autres composants**

| Composant | Cotes prévues | Pièces concernées |
|---|---|---|
| Régulateurs 6 V « 6A » (2) | 39 × 21 × 6 mm | 2.2 côté bras, 4.2 droite |
| Régulateurs « 4A » (2) | 35 × 20 × 5,8 mm | 1.5 |
| Borniers à leviers (2) | 29,5 × 18,2 × 8 mm | 1.5 |
| Connecteur magnétique, 4 contacts | 17,98 × 4 × 4 mm | 5.12, 6.1 |
| Module relais | 72 × 40 × 22 mm | 10.15 |
| Écran LCD 16 × 2 | circuit de 87 × 32 mm, trous à 80 × 25 mm | 10.14 |
| Arrêt d'urgence | 50 mm sous le panneau, bloc de 30 × 37,4 mm | 10.14 |
| Écran tactile Adafruit 1770 | circuit de 50,8 × 81,3 mm, 62,5 mm aux oreilles | 10.17 |
| Lecteur RFID RC522 | 60 × 39,5 × 1,6 mm | 10.10 |
| Moteur 28BYJ-48 | oreilles à 35 mm d'entraxe | 10.3, 10.1 |
| Capteurs AS5600 (6) | 22,9 × 22,5 mm | 8.9, 8.12 |
| Étiquettes RFID | Ø25 mm, 1 mm d'épaisseur au plus | 10.13 |

## Réglages

Communs à toutes les pièces : buse de 0,4 mm, couches de 0,2 mm (profil « 0.20mm Standard » de Bambu Studio), plateau PEI texturé, PLA.

| Réglage | Pour | Parois | Dessus et dessous | Remplissage |
|---|---|---|---|---|
| **Plein** | Pignons, petites poulies, disque à cames, mors | 4 | 4 couches | 100 % |
| **6 parois** | Arbres, grandes poulies, entretoises, compensateur, plaques outil, fourches | 6 | 6 couches | cubique 35 % |
| **4 parois** | Coques, capot, poignet, corps de pince, poussoir | 4 | 4 couches | gyroïde 25 % |
| **3 parois** | Carters, bras maître, potences, cellule | 3 | 4 couches | gyroïde 15 % |

Le réglage de chaque pièce est dans la [liste](#les-pièces-par-sous-ensemble).

## Poser les pièces

Chaque image montre la pièce dans sa pose, vue de dessus puis de dessous :

- **en vert**, ce qui touche le plateau ;
- **en rouge**, ce qui s'imprime au-dessus du vide : sur des supports si l'image porte le mot « supports », en pont sinon.

Pour retrouver la pose dans le trancheur, utiliser « poser sur une face » et choisir la face verte.

**Supports.** Seulement 15 pièces en ont besoin. Prendre des supports arborescents, avec un seuil de 30°. Ne pas les activer ailleurs : ils seraient difficiles à retirer des petits trous.

| Pièce | Où sont les supports |
|---|---|
| 1.2 Embase - capot | sous la portée du roulement 6812 |
| 2.1 Tourelle - arbre creux | sous la couronne dentée |
| 2.2 Tourelle - demi-coque côté bras | sous la joue mince du compensateur |
| 5.4 Rotor J5 - boîtier du changeur | à l'intérieur, sous le plafond et les piliers du servo |
| 5.5 Poignet - nez | au plafond du logement du roulement |
| 5.9 Rotor J5 - flasque avant du changeur | dans le logement du connecteur magnétique |
| 6.1 T1 Plaque outil | dans les deux rainures de la fourche |
| 6.2 T1 Corps de pince | sous la paroi avant, posé sur le plateau |
| 6.4 T1 Mors A | sous la tranche du doigt |
| 6.4 T1 Mors B | sous la tranche du doigt |
| 6.1 T2 Plaque outil | dans les deux rainures de la fourche |
| 6.2 T2 Corps de pince | sous la paroi avant, posé sur le plateau |
| 6.4 T2 Mors A | sous la tranche du doigt |
| 6.4 T2 Mors B | sous la tranche du doigt |
| 6.1 T3 Plaque outil | dans les deux rainures de la fourche |

**Bordure d'accroche.** 39 pièces, petites ou hautes, ont une bordure extérieure de 5 mm, ou de 8 mm pour : 3.7 Bras - entretoise d'arbre J2, 6.4 T1 Mors A, 6.4 T1 Mors B, 6.4 T2 Mors A, 6.4 T2 Mors B. Sans elle, elles se décollent.

**À vérifier avant de lancer.** Le trancheur ne doit donner aucun avertissement. S'il parle d'une zone flottante, c'est que la pose n'est pas la bonne.

## Finitions

- **1.1 Fond d'embase** : l'embout du câble du servo J1 passe dans la fente du pilier une fois ramené à 4,6 mm de large, au cutter.
- **5.1 Corps du poignet** : casser les 3 voiles de 0,9 mm qui ferment les logements des oreilles du servo J5. Ils servent seulement à l'impression.
- **6.1 Plaques outil** : passer une lime plate dans les deux rainures. La fourche du râtelier doit glisser sans accrocher.
- **6.4 Mors et 6.8 Rallonge** : le tube Ø6 doit coulisser dans les trous de Ø6,3. S'il accroche, passer un foret de 6 à la main, sans perceuse. La rallonge 6.8 se colle sur le mors 6.4 T1 Mors B.
- **Logements de roulements** : le roulement entre à la main. S'il est trop serré, gratter le logement ; ne pas forcer, le PLA se fend.
- **Pignons et petites poulies** : enfoncer droit sur la cannelure du servo, avec la vis, par quarts de tour. Si un moyeu se fend, l'aléser à Ø6,2 et le coller à l'époxy sur la cannelure graissée.

## Les patins en caoutchouc

Caoutchouc ou néoprène, à coller.

| Pièce | Nombre | Forme |
|---|---|---|
| 1.9 Patin, sous le plateau | 4 | Ø20 ou 20 × 20 mm, 5 mm d'épaisseur au moins |
| 6.6 Patin de mors, pinces 1 et 2 | 4 | 20 × 16 mm, 0,8 à 1 mm d'épaisseur |
| 6.7 Embout du poussoir | 1 | Ø14, 4 mm d'épaisseur |

## Les pièces, par sous-ensemble

La masse est la matière déposée d'après le tranchage, sans les supports. Les couleurs des vues de la CAO sont celles du dessin : les vraies pièces sont en PLA noir.

### Embase

5 pièces, 294 g. STL dans [`STL/01 Embase/`](STL/01%20Embase/).

![Poses : Embase](poses/01%20Embase.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 1.1 Embase - fond | 1 | 4 parois, gyroïde 25 % | non | non | 170 × 170 × 30 | 91,2 |
| 1.2 Embase - capot | 1 | 4 parois, gyroïde 25 % | oui | non | 140 × 140 × 61 | 170,3 |
| 1.3 Pignon J1 (40 dents) | 1 | plein, 100 % | non | non | 42 × 42 × 10 | 8,4 |
| 1.5 Embase - platine d'alimentation | 1 | 4 parois, gyroïde 25 % | non | non | 106 × 48 × 9 | 19,2 |
| 1.6 Embase - guide central | 1 | 4 parois, gyroïde 25 % | non | non | 16 × 91 × 18 | 4,6 |

### Tourelle

9 pièces, 358 g. STL dans [`STL/02 Tourelle/`](STL/02%20Tourelle/).

![Poses : Tourelle](poses/02%20Tourelle.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 2.1 Tourelle - arbre creux | 1 | 6 parois, cubique 35 % | oui | non | 124 × 124 × 42 | 97,8 |
| 2.2 Tourelle - demi-coque côté bras | 1 | 4 parois, gyroïde 25 % | oui | non | 100 × 158 × 38 | 119,0 |
| 2.2 Tourelle - demi-coque côté courroie | 1 | 4 parois, gyroïde 25 % | non | non | 100 × 158 × 38 | 109,3 |
| 2.3 Carter de courroie J2 | 1 | 3 parois, 15 % | non | non | 98 × 54 × 12 | 15,2 |
| 2.4 Poulie J2 20 dents | 1 | plein, 100 % | non | 5 mm | 17 × 17 × 13 | 1,5 |
| 2.5 Compensateur - corps | 1 | 6 parois, cubique 35 % | non | non | 74 × 16 × 15 | 7,4 |
| 2.6 Compensateur - tige | 1 | 6 parois, cubique 35 % | non | 5 mm | 24 × 10 × 10 | 2,0 |
| 2.7 Tourelle - bague d'arrêt du roulement J1 | 1 | 6 parois, cubique 35 % | non | non | 67 × 67 × 2 | 5,3 |
| 2.8 Tourelle - cale du roulement J1 | 1 | 6 parois, cubique 35 % | non | non | 65 × 65 × 1 | 0,6 |

### Bras

9 pièces, 330 g. STL dans [`STL/03 Bras/`](STL/03%20Bras/).

![Poses : Bras](poses/03%20Bras.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 3.1 Bras - arbre J2 | 1 | 6 parois, cubique 35 % | non | 5 mm | 52 × 52 × 95 | 47,9 |
| 3.2 Bras - demi-coque extérieure | 1 | 4 parois, gyroïde 25 % | non | non | 207 × 207 × 22, en diagonale | 103,2 |
| 3.2 Bras - demi-coque intérieure | 1 | 4 parois, gyroïde 25 % | non | non | 207 × 207 × 30, en diagonale | 119,6 |
| 3.3 Carter de courroie J3 | 1 | 3 parois, 15 % | non | non | 147 × 49 × 14 | 22,7 |
| 3.4 Capot d'axe J2 | 1 | 3 parois, 15 % | non | non | 60 × 60 × 4 | 8,2 |
| 3.5 Poulie J3 20 dents | 1 | plein, 100 % | non | 5 mm | 17 × 17 × 11 | 1,4 |
| 3.6 Bras - manivelle du compensateur | 1 | 6 parois, cubique 35 % | non | non | 61 × 40 × 9 | 7,2 |
| 3.7 Bras - entretoise d'arbre J2 | 1 | 6 parois, cubique 35 % | non | 8 mm | 34 × 34 × 53 | 12,2 |
| 3.8 Bras - poulie J2 60 dents | 1 | 6 parois, cubique 35 % | non | non | 38 × 38 × 10 | 7,4 |

### Avant-bras

6 pièces, 222 g. STL dans [`STL/04 Avant-bras/`](STL/04%20Avant-bras/).

![Poses : Avant-bras](poses/04%20Avant-bras.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 4.1 Avant-bras - arbre J3 | 1 | 6 parois, cubique 35 % | non | 5 mm | 52 × 52 × 70 | 49,9 |
| 4.2 Avant-bras - demi-coque droite | 1 | 4 parois, gyroïde 25 % | non | non | 238 × 68 × 22 | 79,1 |
| 4.2 Avant-bras - demi-coque gauche | 1 | 4 parois, gyroïde 25 % | non | non | 238 × 68 × 21 | 76,5 |
| 4.3 Avant-bras - entretoise d'arbre J3 | 1 | 6 parois, cubique 35 % | non | 5 mm | 34 × 34 × 30 | 6,6 |
| 4.4 Avant-bras - poulie J3 60 dents | 1 | 6 parois, cubique 35 % | non | non | 38 × 38 × 11 | 7,6 |
| 4.5 Avant-bras - axe creux J4 | 1 | 4 parois, gyroïde 25 % | non | 5 mm | 23 × 22 × 14 | 2,5 |

### Poignet et changeur d'outil

13 pièces, 219 g. STL dans [`STL/05 Poignet et changeur/`](STL/05%20Poignet%20et%20changeur/).

![Poses : Poignet et changeur d'outil](poses/05%20Poignet%20et%20changeur.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 5.1 Poignet - corps | 1 | 4 parois, gyroïde 25 % | non | 5 mm | 68 × 65 × 84 | 83,5 |
| 5.2 Poignet - trappe | 1 | 3 parois, 15 % | non | non | 31 × 40 × 4 | 3,6 |
| 5.3 Poignet - capot de passage J4 | 1 | 3 parois, 15 % | non | non | 42 × 42 × 7 | 6,2 |
| 5.4 Rotor J5 - boîtier du changeur | 1 | 4 parois, gyroïde 25 % | oui | 5 mm | 85 × 85 × 39 | 53,2 |
| 5.5 Poignet - nez | 1 | 4 parois, gyroïde 25 % | oui | non | 72 × 78 × 15 | 29,4 |
| 5.6 Pignon de verrou | 1 | plein, 100 % | non | non | 25 × 25 × 11 | 3,4 |
| 5.7 Disque à cames | 1 | plein, 100 % | non | non | 62 × 63 × 5 | 9,2 |
| 5.8 Mors de verrou | 3 | plein, 100 % | non | 5 mm | 15 × 6 × 8 | 0,5 |
| 5.9 Rotor J5 - flasque avant du changeur | 1 | 4 parois, gyroïde 25 % | oui | non | 85 × 85 × 13 | 29,0 |
| 5.10 Rotor J5 - cale de cannelure | 1 | 4 parois, gyroïde 25 % | non | 5 mm | 6 × 6 × 1 | 0,0 |
| 5.12 Rotor J5 - fourreau du connecteur | 1 | 4 parois, gyroïde 25 % | non | non | 6 × 20 × 5 | 0,3 |

### Pince 1 et son râtelier

9 pièces, 190 g. STL dans [`STL/06 Pince 1 et ratelier/`](STL/06%20Pince%201%20et%20ratelier/).

![Poses : Pince 1 et son râtelier](poses/06%20Pince%201%20et%20ratelier.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 6.1 T1 Plaque outil | 1 | 6 parois, cubique 35 % | oui | non | 60 × 60 × 21 | 32,2 |
| 6.2 T1 Corps de pince | 1 | 4 parois, gyroïde 25 % | oui | 5 mm | 86 × 56 × 38 | 41,1 |
| 6.3 T1 Pignon de pince | 1 | plein, 100 % | non | 5 mm | 14 × 14 × 10 | 0,8 |
| 6.4 T1 Mors A | 1 | plein, 100 % | oui | 8 mm | 38 × 29 × 52 | 11,3 |
| 6.4 T1 Mors B | 1 | plein, 100 % | oui | 8 mm | 52 × 48 × 48 | 6,7 |
| 6.8 T1 Rallonge du mors B | 1 | 6 parois, cubique 35 % | non | 5 mm | 9 × 52 × 15 | 5,5 |
| 7.1 Fourche râtelier 1 | 1 | 6 parois, cubique 35 % | non | non | 110 × 92 × 6 | 16,9 |
| 7.2 Potence râtelier 1 | 1 | 3 parois, 15 % | non | 5 mm | 92 × 46 × 125 | 74,8 |
| Repère râtelier 1 | 1 | 3 parois, 15 % | non | non | 24 × 16 × 1 | 0,3 |

### Pince à mors larges et son râtelier

8 pièces, 194 g. STL dans [`STL/07 Pince a mors larges et ratelier/`](STL/07%20Pince%20a%20mors%20larges%20et%20ratelier/).

![Poses : Pince à mors larges et son râtelier](poses/07%20Pince%20a%20mors%20larges%20et%20ratelier.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 6.1 T2 Plaque outil | 1 | 6 parois, cubique 35 % | oui | non | 60 × 60 × 21 | 32,2 |
| 6.2 T2 Corps de pince | 1 | 4 parois, gyroïde 25 % | oui | 5 mm | 86 × 56 × 38 | 41,1 |
| 6.3 T2 Pignon de pince | 1 | plein, 100 % | non | 5 mm | 14 × 14 × 11 | 0,8 |
| 6.4 T2 Mors A | 1 | plein, 100 % | oui | 8 mm | 48 × 29 × 52 | 13,1 |
| 6.4 T2 Mors B | 1 | plein, 100 % | oui | 8 mm | 48 × 62 × 52 | 14,3 |
| 7.1 Fourche râtelier 2 | 1 | 6 parois, cubique 35 % | non | non | 110 × 92 × 6 | 16,9 |
| 7.2 Potence râtelier 2 | 1 | 3 parois, 15 % | non | 5 mm | 92 × 46 × 125 | 74,8 |
| Repère râtelier 2 | 1 | 3 parois, 15 % | non | non | 24 × 16 × 1 | 0,3 |

### Poussoir et son râtelier

5 pièces, 140 g. STL dans [`STL/08 Poussoir et ratelier/`](STL/08%20Poussoir%20et%20ratelier/).

![Poses : Poussoir et son râtelier](poses/08%20Poussoir%20et%20ratelier.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 6.1 T3 Plaque outil | 1 | 6 parois, cubique 35 % | oui | non | 60 × 60 × 21 | 32,2 |
| 6.5 T3 Poussoir | 1 | 4 parois, gyroïde 25 % | non | 5 mm | 44 × 44 × 62 | 15,0 |
| 7.1 Fourche râtelier 3 | 1 | 6 parois, cubique 35 % | non | non | 110 × 92 × 6 | 16,9 |
| 7.2 Potence râtelier 3 | 1 | 3 parois, 15 % | non | 5 mm | 92 × 46 × 125 | 75,7 |
| Repère râtelier 3 | 1 | 3 parois, 15 % | non | non | 24 × 16 × 1 | 0,3 |

### Bras maître

20 pièces, 227 g. STL dans [`STL/09 Bras maitre/`](STL/09%20Bras%20maitre/).

![Poses : Bras maître](poses/09%20Bras%20maitre.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 8.1 Maître - embase | 1 | 3 parois, 15 % | non | non | 96 × 96 × 51 | 54,8 |
| 8.2 Maître - tourelle | 1 | 3 parois, 15 % | non | 5 mm | 80 × 80 × 88 | 37,9 |
| 8.3 Maître - bras | 1 | 3 parois, 15 % | non | non | 148 × 40 × 19 | 24,5 |
| 8.4 Maître - avant-bras | 1 | 3 parois, 15 % | non | non | 148 × 40 × 9 | 22,9 |
| 8.5 Maître - poignet | 1 | 3 parois, 15 % | non | non | 49 × 40 × 19 | 8,9 |
| 8.6 Maître - poignée | 1 | 3 parois, 15 % | non | 5 mm | 43 × 28 × 68 | 14,6 |
| 8.7 Maître - gâchette | 1 | 3 parois, 15 % | non | 5 mm | 30 × 10 × 8 | 1,2 |
| 8.9 Maître - supports de capteur | 5 | 3 parois, 15 % | non | non | 40 × 40 × 15 | 9,0 |
| 8.10 Maître - porte-aimants | 5 | 3 parois, 15 % | non | 5 mm | 11 × 11 × 11 | 0,8 |
| 8.11 Maître - palier J5 | 1 | 3 parois, 15 % | non | non | 40 × 41 × 8 | 6,8 |
| 8.12 Maître - support de capteur de gâchette | 1 | 3 parois, 15 % | non | non | 40 × 46 × 7 | 6,1 |
| 8.13 Maître - capuchon de couplage | 1 | 4 parois, gyroïde 25 % | non | 5 mm | 10 × 10 × 7 | 0,4 |

### Cellule : convoyeur, bacs, pupitre, écran tactile

39 pièces, 946 g. STL dans [`STL/10 Cellule/`](STL/10%20Cellule/).

![Poses : Cellule : convoyeur, bacs, pupitre, écran tactile](poses/10%20Cellule.png)

| Pièce | Nombre | Réglages | Supports | Bordure | Encombrement, posée (mm) | Masse d'une pièce (g) |
|---|---|---|---|---|---|---|
| 10.1 Rouleau d'entraînement | 1 | 3 parois, 15 % | non | 5 mm | 41 × 41 × 61 | 23,4 |
| 10.2 Rouleau tendeur | 1 | 3 parois, 15 % | non | 5 mm | 41 × 41 × 54 | 23,1 |
| 10.3 Flasque convoyeur côté robot - moitié moteur | 1 | 3 parois, 15 % | non | non | 185 × 60 × 16 | 36,0 |
| 10.3 Flasque convoyeur extérieur - moitié moteur | 1 | 3 parois, 15 % | non | non | 185 × 60 × 6 | 35,5 |
| 10.4 Flasque convoyeur côté robot - moitié tendeur | 1 | 3 parois, 15 % | non | non | 165 × 60 × 15 | 32,6 |
| 10.4 Flasque convoyeur extérieur - moitié tendeur | 1 | 3 parois, 15 % | non | non | 165 × 60 × 15 | 32,5 |
| 10.5 Palier tendeur côté robot | 1 | 3 parois, 15 % | non | non | 36 × 28 × 21 | 4,4 |
| 10.5 Palier tendeur extérieur | 1 | 3 parois, 15 % | non | non | 36 × 28 × 21 | 4,4 |
| 10.6 Guide de centrage côté robot | 1 | 3 parois, 15 % | non | non | 230 × 24 × 19 | 18,5 |
| 10.6 Guide de centrage extérieur | 1 | 3 parois, 15 % | non | non | 230 × 24 × 19 | 18,9 |
| 10.7 Équerres | 4 | 3 parois, 15 % | non | non | 20 × 21 × 18 | 2,7 |
| 10.8 Traverse y175 | 1 | 3 parois, 15 % | non | non | 60 × 32 × 16 | 13,8 |
| 10.8 Traverse y90 | 1 | 3 parois, 15 % | non | non | 60 × 32 × 16 | 13,8 |
| 10.9 Sole de glissement | 1 | 3 parois, 15 % | non | non | 232 × 60 × 3 | 35,9 |
| 10.10 Support lecteur RFID | 1 | 3 parois, 15 % | non | non | 60 × 68 × 10 | 14,1 |
| 10.11 Support capteur IR | 1 | 3 parois, 15 % | non | 5 mm | 33 × 31 × 14 | 3,2 |
| 10.12 Bacs | 3 | 3 parois, 15 % | non | non | 84 × 84 × 40 | 61,5 |
| 10.13 Pièces à trier | 9 | 3 parois, 15 % | non | non | 30 × 30 × 25 | 9,6 |
| 10.14 Boîtier de pupitre | 1 | 3 parois, 15 % | non | non | 200 × 115 × 64 | 149,1 |
| 10.15 Fond de pupitre | 1 | 3 parois, 15 % | non | non | 228 × 100 × 10 | 61,6 |
| 10.16 Coins de calage de l'alimentation | 4 | 3 parois, 15 % | non | non | 38 × 38 × 16 | 5,0 |
| 10.17 Boîtier d'écran tactile | 1 | 3 parois, 15 % | non | non | 88 × 129 × 76 | 96,8 |
| 10.18 Fond d'écran tactile | 1 | 3 parois, 15 % | non | non | 116 × 104 × 9 | 27,5 |
