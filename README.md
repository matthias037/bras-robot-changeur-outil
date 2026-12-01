# Bras robot 5 axes à changeur d'outil, piloté par un bras maître

![Animation : tri d'une pièce puis changement d'outil, piloté par le bras maître](docs/images/Animation_V1.3_tri_et_changement_outil.gif)

*Les 6 phases du cycle, bout à bout : prise de la pièce, transport vers le bac, dépose, rangement de la pince 1, trajet vers la pince à mors larges, départ avec celle-ci. Tout est piloté par le seul bras maître. Version vidéo : [MP4](docs/images/Animation_V1.3_tri_et_changement_outil.mp4).*

## Le projet en deux phrases

Une cellule de tri lit l'étiquette RFID de chaque pièce sur un convoyeur. Un bras robot 5 axes la dépose dans le bon bac ; il change seul d'outil grâce à un changeur à 3 mors et à un connecteur magnétique, avec deux pinces et un poussoir rangés sur des râteliers.

Un petit **bras maître** (« mimic ») pilote le robot en direct : on le bouge à la main, le robot copie ses gestes.

C'est un projet ISC3 du **BUT GMP d'Alençon** (groupe CPD 4, « Bras de robot »). Ce dépôt contient la **version V1.3** : la CAO complète, les fichiers d'impression, les nomenclatures et les scripts qui fabriquent le modèle.

## Sommaire

1. [Vues](#vues)
2. [Contenu du dépôt](#contenu-du-dépôt)
3. [L'histoire des versions](#lhistoire-des-versions)
4. [La cellule et le cycle](#la-cellule-et-le-cycle)
5. [La mécanique](#la-mécanique)
6. [L'électronique](#lélectronique)
7. [Les couples calculés](#les-couples-calculés)
8. [La fabrication](#la-fabrication)
9. [La nomenclature et le budget](#la-nomenclature-et-le-budget)
10. [Ce qui a été vérifié](#ce-qui-a-été-vérifié)
11. [Les essais à mener](#les-essais-à-mener)
12. [Limites connues](#limites-connues)
13. [Régénérer la CAO avec les scripts](#régénérer-la-cao-avec-les-scripts)
14. [La Release](#la-release)
15. [Crédits](#crédits)
16. [Auteur et licences](#auteur-et-licences)

## Vues

| | |
|---|---|
| ![Cellule complète](docs/images/01_cellule.png) | ![Vue de dessus](docs/images/02_vue_de_dessus.png) |
| **La cellule complète.** Robot, convoyeur, bacs, râteliers, pupitre et bras maître. | **Vue de dessus.** Tous les postes tiennent entre −82° et +82° autour du robot. |
| ![Robot](docs/images/03_robot.png) | ![Robot côté courroies](docs/images/04_robot_cote_courroies.png) |
| **Le robot.** Coques en PETG gris clair, gabarit d'un robot industriel réduit. | **Côté courroies.** Les carters cachent les courroies GT2 de l'épaule et du coude. |
| ![Poignet et changeur](docs/images/05_poignet_changeur.png) | ![Râteliers](docs/images/06_rateliers.png) |
| **Poignet et changeur d'outil.** La pince 1 est montée ; ses mors glissent sur deux tubes Ø6. | **Les râteliers.** Pince 1, pince à mors larges et poussoir attendent sur leur fourche. |
| ![Bras maître](docs/images/07_bras_maitre.png) | ![Écorché du robot](docs/images/08_ecorche_robot.png) |
| **Le bras maître.** Même structure que le robot, à l'échelle 0,6. | **Écorché.** Coques transparentes : servos, arbres creux, roulements et câblage. |
| ![Écorché côté courroies](docs/images/09_ecorche_cote_courroies.png) | |
| **Écorché côté courroies.** Poulies 20 et 60 dents, compensateur d'épaule. | |

## Contenu du dépôt

```
.
├── README.md                ce fichier
├── LICENSE                  licence MIT des scripts (dossier cao/)
├── LICENSE-CAO              licence CC BY 4.0 de la CAO, des STL, des images et des tableaux
├── cao/                     scripts qui génèrent la V1.3 (FreeCAD + NØDE CAD)
│   └── lots_v13/            lots de commandes NØDE CAD déjà générés, et données de contrôle
├── modele/                  modèle NØDE CAD (.nodecad) et export STEP
├── fabrication/             97 STL rangés par sous-ensemble et guide d'impression
├── nomenclature/            nomenclature et liste des composants (Excel)
└── docs/images/             vues, animation GIF et MP4
```

| Fichier | Contenu |
|---|---|
| `modele/Cellule_V1.3_pose_origine.nodecad` | Modèle assemblé, tous les axes à 0 (bras vertical, outil horizontal). |
| `modele/Cellule_V1.3_avec_etudes_de_mouvement.nodecad` | Même modèle, avec les 6 études de mouvement du cycle. |
| `modele/Cellule_V1.3.step` | Export STEP (AP242) de toute la cellule, lisible par tous les logiciels de CAO. |
| `fabrication/STL/` | Un STL par pièce imprimée : 97 fichiers en 10 dossiers (embase, tourelle, bras, etc.). |
| `fabrication/Guide_impression_V1.3.md` | Profils de réglage, conseils d'orientation, matière et masse de chaque pièce. |
| `nomenclature/Nomenclature_V1.3.xlsx` | Toutes les pièces : matière, procédé, masse, et pourquoi une pièce n'est pas imprimée. |
| `nomenclature/Liste_des_composants_V1.3.xlsx` | Tout ce qu'il faut réunir : composants, quantités, prix estimés, filament. |
| `docs/images/` | Les 9 vues ci-dessus et l'animation (GIF et MP4). |
| `cao/` | Les scripts de génération (voir [plus bas](#régénérer-la-cao-avec-les-scripts)). |

Les fichiers `.nodecad` s'ouvrent dans [NØDE CAD](https://github.com/matthias037/node-cad). Le fichier STEP s'ouvre dans FreeCAD, SolidWorks, Fusion, Creo, etc.

## L'histoire des versions

Le robot a connu quatre versions en une semaine. Chacune corrige ce que la précédente avait appris.

### V1 : la cellule complète

- **Le gabarit** est celui d'un robot industriel FANUC LR Mate 200iD, réduit à environ 0,55.
- L'axe J2 est à 180 mm au-dessus du plateau. Le bras et l'avant-bras font chacun 180 mm.
- **Les servos** : des DS3218 pour J1 à J3, un MG996R pour J4, des MG90S pour J5, le verrou et les pinces.
- **Les transmissions** : J1 par engrenage 1:1 et arbre creux ; J2 par courroie GT2 3:1 avec un ressort compensateur ; J3 par courroie 2:1 ; J5 par engrenage, servo décalé.
- **Le changeur d'outil** : 3 billes d'acier sur 3 paires de goupilles pour positionner l'outil, un pêne coulissant pour le tenir, 6 contacts à ressort pour le courant.
- **Le câblage** : une Arduino Mega dans l'embase, et deux Arduino Nano reliées par un bus RS-485.
- **Bilan** : 176 corps, 94 pièces imprimées.
- **Ce qu'on a appris** : les jeux du changeur étaient trop serrés pour un bras à servos. Le pêne tenait l'outil sans le plaquer contre ses billes. Et rien ne détectait sa position.

### V1.1 : seulement les servos de l'IUT

- **Pourquoi** : il fallait utiliser les servos disponibles à l'IUT, des MG996R et des Parallax.
- J1 à J4 passent sur **MG996R**. J5, le verrou et les pinces passent sur **Parallax**.
- **J3 passe en 3:1** (au lieu de 2:1), comme J2 : le MG996R est moins fort que le DS3218.
- **Les butées suivent la vraie course des servos** : J1 ±85°, J2 et J3 de −15 à +45°, J4 de −60 à +120°, J5 ±90°.
- **La cellule est resserrée** entre −82° et +82°. Ainsi J1 reste en prise directe, sans réduction.
- **J5 passe dans l'axe du poignet**, avec une spirale de ruban souple pour les câbles.
- **Le changeur est corrigé** : coin de 6° qui tire l'outil, entonnoir de capture, pointe de centrage, fin de course en série avec l'identification de l'outil, ressort éjecteur.
- **Les râteliers deviennent flottants** : la plaque outil repose librement sur une fourche en entonnoir.
- **Les pinces** : pignon et deux crémaillères, 8 mm de course par mors, 46 mm d'ouverture.

### V1.2 : un nouveau changeur à 3 mors

- **Pourquoi** : le groupe a proposé un changeur plus simple, sans billes, ni goupilles, ni contacts dorés à acheter.
- **Le principe** : un servo fait tourner un **disque à cames**. Ses 3 rainures en spirale poussent **3 mors** vers le centre.
- Les mors, taillés à 45°, entrent dans 3 encoches de la **queue de l'outil**. Ils le centrent, bloquent sa rotation et le tirent contre la face du changeur.
- **Il tient sans courant** : la spirale n'est inclinée que de 8,4°, moins que l'angle de frottement (environ 11°).
- **Un connecteur magnétique** à 5 points apporte le courant à l'outil. Ses aimants guident aussi le dernier millimètre.
- **La plaque outil** a des rainures fermées : la fourche du râtelier la retient quand le bras repart.
- **Bilan** : 166 corps, 84 % des pièces mécaniques imprimées (74 % avant), achats estimés à 446 €.

### V1.3 : les idées du SO-ARM102 et le matériel réel de l'IUT

- **Pourquoi** : rendre le bras plus rigide et plus facile à fabriquer, en reprenant des idées du bras libre [SO-ARM102](https://github.com/roboninecom/SO-ARM102) de Robonine.
- **La tourelle tourne sur un grand roulement 6812** (60 × 78 × 10). Il remplace deux roulements 6806 et un palier. La base a moins de jeu et laisse passer les câbles par un trou de Ø60.
- **Les mors des pinces glissent sur 2 tubes aluminium Ø6.** Ils n'ont plus de jeu, et la course passe à 15 mm par mors : 60 mm d'ouverture au lieu de 46.
- **25 pièces porteuses passent en PET-CF** (PETG chargé de fibre de carbone) : arbres, pignons, poulies, cames, mors, plaques outils, fourches.
- **Les dentures sont imprimées pleines** (remplissage 100 %), pour ne pas casser.
- **Le bras maître passe en PLA**, plus léger. Des joints toriques freinent ses articulations : il garde sa pose quand on le lâche.
- **Un dossier de fabrication complet** : 97 STL et un guide d'impression.
- **Un protocole d'essais chiffré**, repris de celui publié pour le SO-ARM102.
- **Puis l'IUT a répondu à notre liste de besoins** : il n'avait ni servos Parallax, ni Arduino Nano. Alors :
  - les **8 servos sont des MG996R**. Ils ont le même encombrement que les Parallax : aucune pièce imprimée ne change ;
  - **une seule Arduino Mega** pilote tout. Les Nano, les modules RS-485 et le bus disparaissent ;
  - la spirale de câbles de J1 passe à **16 conducteurs** ;
  - le budget tombe à **environ 293 €**.
- **Ajustement** : la pince est plus haute. Le bras rentre donc à 140 mm de l'axe (au lieu de 170) avant de pivoter vers un râtelier, et les râteliers reculent de 10 mm.
- **Non repris du SO-ARM102**, faute de servos adaptés : les très grandes courses, la caméra de poignet et l'apprentissage par imitation.

## La cellule et le cycle

La cellule tient sur un plateau de **870 × 890 mm**. Elle comprend :

- **le robot 5 axes**, au centre ;
- **un convoyeur** à bande, entraîné par un petit moteur pas à pas, avec un **lecteur RFID** et un capteur infrarouge ;
- **3 bacs de tri** (rouge, jaune, bleu) ;
- **3 râteliers** : la pince 1, la pince à mors larges et le poussoir ;
- **un pupitre** : écran LCD, boutons, arrêt d'urgence, sélecteur AUTO / MIMIC ;
- **le bras maître**, à côté du robot.

Tous les postes sont sur un cercle d'environ 240 mm de rayon, entre −82° et +82° autour de J1.

**Le cycle étudié** (6 phases, celles de l'animation) :

1. **Prise de la pièce** sur le convoyeur, avec la pince 1.
2. **Transport** vers le bac qui correspond à l'étiquette RFID.
3. **Dépose** dans le bac, puis dégagement.
4. **Rangement de la pince 1** sur son râtelier : le bras glisse la plaque outil dans la fourche, la pose, puis ouvre les mors.
5. **Transfert à vide** vers la pince à mors larges.
6. **Prise de la pince à mors larges** : le bras se pose, ferme les mors, soulève l'outil de 1,3 mm, puis le sort.

## La mécanique

### Les axes

| Axe | Servo | Transmission | Butées | Course dans les 6 phases animées |
|---|---|---|---|---|
| J1 (base) | MG996R | Pignon 40 dents sur couronne 40 dents (1:1), tourelle sur roulement 6812 | ±85° | 139° (164° pour atteindre tous les postes, de −82° à +82°) |
| J2 (épaule) | MG996R | Courroie GT2 20 → 60 dents (3:1) et ressort compensateur | −15° à +45° | 41° |
| J3 (coude) | MG996R | Courroie GT2 20 → 60 dents (3:1) | −15° à +45° | 42° |
| J4 (tangage du poignet) | MG996R | Prise directe, roulement 6803 | −60° à +120° | 32° |
| J5 (rotation de l'outil) | MG996R | Prise directe dans l'axe, roulement 6806, spirale de câbles | ±90° | 90° |
| Verrou du changeur | MG996R | Pignon 24 dents sur couronne frontale 56 dents | 126° au pignon | 126° |
| Pince 1 / pince à mors larges | MG996R (un par pince) | Pignon 12 dents et 2 crémaillères | 15 mm par mors | 143° au pignon |

- Les courses de J1 à J5 sont celles de l'axe. Pour J2 et J3, le servo tourne 3 fois plus.
- **Dimensions** : axe J2 à 180 mm du plateau, bras de 180 mm, avant-bras de 180 mm.
- **Arbres creux** : tous les câbles passent dans les axes. Aucun n'est visible.
- **Course réelle** : elle varie d'un MG996R à l'autre (de 120° à 180°). On mesure chaque servo au banc et on garde les plus grandes courses pour J1 et les pinces.

### Les courroies 3:1

- L'épaule et le coude sont entraînés par des **courroies GT2 fermées** de 6 mm.
- Une poulie de **20 dents** sur le servo entraîne une poulie de **60 dents** sur l'axe : le couple est multiplié par 3.
- Le servo tourne donc de 3° quand l'axe tourne de 1°. C'est pour ça que les butées de J2 et J3 sont plus courtes : 60° à l'axe pour 180° au servo.
- Les poulies sont imprimées. Les poulies de 60 dents font corps avec les arbres creux.
- Les carters en PLA mat cachent les courroies.

### Le ressort compensateur

- Il est entre la tourelle et le bras, du côté de l'épaule.
- C'est un **ressort de traction du commerce**, logé dans un corps imprimé et une tige imprimée.
- Il reprend environ **la moitié du couple de pesanteur** de J2.
- Sans lui, l'épaule demanderait environ 75 % du couple du servo.

### Le roulement 6812 de la tourelle

- Un seul roulement **6812-2RS (60 × 78 × 10 mm)** porte toute la tourelle. Il est logé dans le dessus de l'embase.
- La tourelle s'y emboîte par une collerette. Il reste 1 mm de jeu au-dessus de la bague extérieure.
- Il est plus rigide au basculement que deux petits roulements.
- Son grand trou central (Ø60) laisse passer la spirale de câbles de J1.

### Le changeur d'outil

- **Le boîtier** fait environ Ø85 × 40 mm. Il est porté par le rotor de J5.
- **Le mécanisme** :
  - le servo de verrou fait tourner un **pignon de 24 dents** ;
  - ce pignon engrène sur une **couronne à denture frontale de 56 dents**, taillée sous le **disque à cames** ;
  - quand le pignon tourne de 126°, le disque tourne de 54° ;
  - le disque porte **3 rainures en spirale**. Chacune guide le téton d'un mors, qui avance ou recule de 3 mm.
- **L'outil** porte une **queue** de Ø20 avec 3 encoches à 120°. Le bout des mors, à 45°, entre dans ces encoches.
- Les mors **centrent** l'outil, **bloquent sa rotation** et le **tirent** contre la face du changeur. C'est cette face plane qui positionne l'outil.
- **Force de maintien** : environ 32 N avec le servo à 60 %, 54 N à fond. Il en faut au moins 27 à 29 N.
- **Il tient sans courant** : la spirale est inclinée de 8,4°, sous l'angle de frottement (environ 11°). Le programme envoie le servo à 126°, puis coupe son signal.
- **La capture** : un entonnoir conique (de Ø27 à Ø20,6) rattrape ±3 mm de décalage. La pointe de la queue est chanfreinée.
- **Le courant** : un **connecteur magnétique à 5 points** (6 V, masse, signal du servo, identification, réserve). Environ 2 A par contact. Ses aimants guident le dernier millimètre et servent de détrompeur.
- **La sécurité** : un micro-interrupteur sur le disque à cames est câblé en série avec la résistance d'identification. Une identification valide prouve donc que l'outil est verrouillé. L'outil n'est alimenté qu'une fois verrouillé et identifié.

### Les pinces guidées sur tubes

- **Deux pinces** : la pince 1 et la pince à mors larges. Le troisième outil est un **poussoir passif**, sans servo.
- Chaque pince a son propre MG996R, couché dans le corps de pince.
- Un **pignon de 12 dents** entraîne **2 crémaillères**, une par mors. Les mors s'écartent ou se serrent ensemble.
- Les mors **coulissent sur 2 tubes aluminium Ø6 × 4**, tenus par deux joues à l'avant du corps. Les tubes sont de part et d'autre de la pièce saisie.
- **Course** : 15 mm par mors, soit **60 mm d'ouverture**.
- **Serrage** : on serre par une consigne de position, sans bloquer le servo. Le courant reste sous 1 A, sous la limite du connecteur magnétique (un MG996R bloqué tire environ 2,5 A).
- Les deux pinces utilisent la même sortie servo : seul l'outil accroché reçoit le signal, par le connecteur magnétique.
- **Les râteliers** : une plaque outil de 60 × 60 × 11 mm avec deux rainures fermées, sur une fourche en entonnoir. La fourche a 2,6 mm de jeu vertical. Quand le bras repart, elle retient l'outil contre l'attraction de l'aimant.

### Le bras maître

- Il a **la même structure que le robot**, à l'échelle **0,6**.
- Ses 5 articulations et sa gâchette portent chacune un **capteur magnétique AS5600**.
- La gâchette commande la pince : relâchée, la pince est ouverte ; pressée à fond, elle est fermée.
- Un **bouton de couplage** (homme mort) sur la poignée : le robot ne suit que si on l'appuie.
- Un **élastique** compense son poids, et des **joints toriques 8 × 2** freinent ses articulations (prévus dans la liste, non dessinés).
- Il est imprimé en **PLA** : il ne porte rien.

## L'électronique

Une seule **Arduino Mega 2560**, dans l'embase, pilote toute la cellule.

| Où | Ce qu'il y a | Ce qu'il alimente ou commande |
|---|---|---|
| Embase | Arduino Mega, régulateur 6 V 3 A | J1 ; 7 sorties servo du bras ; les 6 capteurs AS5600 du bras maître et l'identification de l'outil (entrées analogiques) ; convoyeur, RFID, pupitre |
| Spirale de J1 | Nappe 16 conducteurs | 12 V ×4, masse ×4, 6 signaux servo (J2 à J5, verrou, pince), identification de l'outil, commande de l'alimentation de l'outil |
| Tourelle | Module d'alimentation A : régulateur 6 V 10 A | J2, J3 |
| Avant-bras | Module d'alimentation B : régulateur 6 V 5 A et MOSFET de l'outil | J4, J5, verrou, outil |
| Spirale de J5 | Nappe 8 conducteurs | Verrou, outil, identification |

- **8 servos MG996R** (11 kg·cm à 6 V, 55 g) : J1 à J5, le verrou et les 2 pinces. On en prévoit **10**, dont 2 de rechange.
- **6 capteurs AS5600** sur le bras maître (5 articulations et la gâchette), lus en analogique par la Mega.
- **Les nappes** : la spirale de J1 est une nappe de 16 conducteurs au pas de 1,27 mm (20,3 mm de large). Celle de J5 a 8 conducteurs et tourne de ±90°.
- **L'alimentation** : un bloc 12 V 10 A, puis des régulateurs 6 V au plus près des servos.
- **Mode MIMIC** : la Mega lit les 6 capteurs en moins de 1 ms. Le servo suit à la trame suivante (20 ms).
- **La Mega suffit** : 7 servos, 7 entrées analogiques sur 16, une trentaine de broches numériques sur 54.
- **Le reste de la cellule** : lecteur RFID RC522, capteur infrarouge, moteur pas à pas 28BYJ-48 du convoyeur, écran LCD 16 × 2, boutons, LED, arrêt d'urgence, sélecteur AUTO / MIMIC.

## Les couples calculés

Couples statiques de pesanteur, avec les masses de la CAO et une charge de **100 g** au point de prise. Les effets dynamiques ne sont pas comptés.

| Axe | Au joint, pendant le cycle | Au joint, pire cas | Au servo, pire cas | Part des 11 kg·cm du MG996R |
|---|---|---|---|---|
| J2 (courroie 3:1 et ressort) | 16,1 kg·cm | 24,9 kg·cm | 4,4 kg·cm | 40 % |
| J3 (courroie 3:1) | 10,7 kg·cm | 16,3 kg·cm | 5,7 kg·cm | 52 % |
| J4 (direct) | 0,2 kg·cm | 5,3 kg·cm | 5,3 kg·cm | 48 % |

- Le **pire cas** est le bras tendu en butée. Il dépasse un peu la moitié du couple du servo au coude.
- Ce cas n'arrive pas pendant le tri : le coude y reste sous **34 %** et l'épaule sous **26 %**.
- Les MG996R du poignet, du verrou et de la pince pèsent 39 g de plus que les servos Parallax prévus avant. Avec les Parallax, le pire cas était de 37 %, 49 % et 45 %.
- L'essai d'échauffement (plus bas) vérifiera ces valeurs.

Le calcul est dans `cao/couples_v13.py`, et son résultat dans `cao/lots_v13/couples.json`.

## La fabrication

**Règle du projet : tout ce qui s'imprime sans perte de fonction est imprimé.**

- **97 pièces imprimées**, chacune avec son STL dans `fabrication/STL/`, rangées en 10 sous-ensembles.
- Les pièces sont ramenées à l'origine. On choisit l'orientation dans le trancheur (conseils dans le guide).
- Le guide complet est dans [`fabrication/Guide_impression_V1.3.md`](fabrication/Guide_impression_V1.3.md).

### Les matières

| Matière | Pièces | Masse CAO | Avec 30 % de marge | Usage |
|---|---|---|---|---|
| PET-CF | 25 | 323 g | 420 g | Pièces porteuses internes et dentures : arbres, pignons, poulies, cames, mors, plaques outils, fourches |
| PETG | 22 | 1 242 g | 1 615 g | Coques visibles en gris clair, corps de pince, boîtier du changeur, cellule |
| PLA | 41 | 961 g | 1 249 g | Carters, capots, trappes, repères, bras maître |
| TPU 95A | 9 | 8 g | 10 g | Patins de mors, embout du poussoir, patins antidérapants |

Au total, environ **2,5 kg de filament**.

### Les profils d'impression

| Profil | Pour | Matière | Couche | Parois | Remplissage |
|---|---|---|---|---|---|
| A | Pièces porteuses | PET-CF | 0,20 mm | 6 | 30 % cubique, recuit conseillé 1 h à 65-70 °C |
| B | Dentures et cames | PET-CF | 0,16 mm | 4 | 100 % |
| C | Coques | PETG gris clair | 0,20 mm | 4 | 25 % gyroïde |
| D | Carters | PLA mat gris clair | 0,20 mm | 3 | 15 % gyroïde |
| E | Bras maître | PLA | 0,20 mm | 3 | 15 % gyroïde |
| F | Pièces souples | TPU 95A | 0,20 mm | 3 | 100 % |

Ces réglages s'inspirent de ceux publiés pour le SO-ARM102. Il faut les valider sur une première impression.

### Ce qui reste du commerce

Hors électronique, **21 pièces** ne sont pas imprimées. Chacune a une raison, notée dans la nomenclature.

| Pièce | Nombre | Pourquoi |
|---|---|---|
| Roulements (608ZZ, 6803, 6806, 6812) | 10 | Rigidité et durée de vie des articulations |
| Tubes aluminium Ø6 × 4 | 4 | Guidage des mors : il faut une tige bien droite et qui glisse |
| Courroies GT2 et bande du convoyeur | 3 | Le pas des dents doit rester exact |
| Axe et tige filetée M8 du convoyeur | 2 | Ils travaillent en flexion |
| Plateau support | 1 | 870 × 890 mm, trop grand pour une imprimante |
| Élastique du bras maître | 1 | Élément élastique |

La visserie, les inserts et les câbles ne sont pas dessinés.

## La nomenclature et le budget

- [`nomenclature/Nomenclature_V1.3.xlsx`](nomenclature/Nomenclature_V1.3.xlsx) : **169 pièces** en 90 références. Pour chaque pièce : matière, procédé, masse, imprimée ou non, et pourquoi. **97 pièces mécaniques sur 118 sont imprimées (82 %).**
- [`nomenclature/Liste_des_composants_V1.3.xlsx`](nomenclature/Liste_des_composants_V1.3.xlsx) : tout ce qu'il faut réunir, avec quantités, prix estimés et source du prix.
  - Les lignes **vertes** sont déjà à l'IUT (servos, carte Arduino, etc.).
  - Les lignes **orange** sont probablement au fablab, à vérifier (environ 156 €).
  - Les autres sont **à acheter : environ 243 €**.
  - Au pire, si rien d'orange n'est trouvé : environ 398 €.
- **Budget demandé : environ 293 €**, soit 266,50 € d'achats et 10 % d'imprévus.
- Les servos et la carte sont fournis par l'IUT : plus rien à acheter de ce côté.
- Les prix sont des **estimations**, à vérifier chez les fournisseurs.

## Ce qui a été vérifié

- **Géométrie** : 169 corps, tous valides et d'un seul solide.
- **Double calcul** : chaque corps est construit deux fois, dans FreeCAD et dans NØDE CAD. Les volumes sont identiques à 0,0000 % près, lot par lot.
- **Pose d'origine** : aucune interférence, hormis l'engrènement voulu du pignon de verrou dans la couronne du disque.
- **Balayage FreeCAD** : **232 poses** sur les 6 phases, ouverture des pinces à 60 mm et changement d'outil compris. Il ne reste aucune interférence.
- **Assemblage NØDE CAD** : 30 composants, aucun conflit de liaison.
- **Collisions en mouvement (NØDE CAD)** : aucune sur les 6 phases. Il ne reste que des contacts glissants voulus :
  - les tubes dans les moyeux des mors (0,03 mm au plus) ;
  - les arbres dans leurs roulements (0,04 mm) ;
  - la courroie sur sa poulie au coude (0,11 mm).

## Les essais à mener

Protocole repris de celui publié pour le SO-ARM102.

| Essai | Méthode | Ce qu'on attend |
|---|---|---|
| Rigidité | Bras tendu à l'horizontale, 300 g au point outil, comparateur sous la pince. D'abord avec des cales imprimées à la place des servos, puis avec les servos. | Flèche de quelques millimètres |
| Jeu de la base | Comparateur à 300 mm de l'axe, J1 tenu, on pousse dans les deux sens | Jeu au point outil sous ±2 mm |
| Répétabilité | 30 retours sur une même pose, comparateur | Écart sous ±1 mm |
| Échauffement | Cycle de tri en boucle 15 min avec 100 g, thermomètre sur J2, J3, J4 | Boîtiers sous 55 °C |
| Course des servos | Chaque MG996R balayé de 500 à 2 500 µs, rapporteur sur le palonnier | Les plus grandes courses pour J1 (164°) et les pinces (143°) |
| Courant | Pince ampèremétrique sur le 12 V pendant le cycle, puis sur le 6 V de l'outil pendant un serrage | Moyenne et crête relevées ; outil sous 1 A en serrage |
| Changeur | 100 changements d'outil, arrachement au peson, contrôle du connecteur magnétique | Plus de 98 % de réussite, arrachement d'au moins 50 N |
| Latence du mode MIMIC | Vidéo à 240 images/s du maître et du robot | Moins de 50 ms pour des gestes jusqu'à 100 °/s |

## Limites connues

- **Les couples sont statiques.** La vitesse réelle reste limitée par les servos.
- **Les dentures et les cames imprimées s'usent.** Il faut prévoir de les réimprimer.
- **La force de l'aimant** du connecteur doit rester faible devant ce que la fourche peut retenir. Il faut l'essayer avant de figer les rainures.
- **Les jeux d'impression ne sont pas modélisés**, ni la visserie, ni les câbles. Il faut une maquette du changeur seul avant le robot complet.
- **La course des MG996R** varie d'un exemplaire à l'autre : à mesurer au banc.
- **Rien n'est encore fabriqué** : ce dépôt est un dossier de conception. Les essais ci-dessus restent à faire.

## Régénérer la CAO avec les scripts

Le modèle n'est pas dessiné à la main : il est **généré par des scripts Python**. Chaque opération crée la pièce deux fois, dans FreeCAD (pour calculer volumes et masses) et sous forme de commandes pour NØDE CAD. On peut donc tout reconstruire, ou modifier une cote et relancer.

### Ce qu'il faut

- **FreeCAD 1.x** (`freecadcmd`) : pour les générateurs, les contrôles et les STL.
- **Python 3** avec **openpyxl** : pour les tableaux Excel.
- **NØDE CAD** et son outil en ligne de commande `node-cad-cli` : [github.com/matthias037/node-cad](https://github.com/matthias037/node-cad).
- **ffmpeg** : pour l'animation.

### Les scripts de `cao/`

| Script | Rôle |
|---|---|
| `gen_v13.py` | Générateur principal de la V1.3 : écrit les lots de commandes NØDE CAD dans `lots_v13/`, avec le volume et le nombre de corps attendus. |
| `gen_lib.py` | Petit langage de construction : chaque opération produit la commande NØDE CAD et la même géométrie dans FreeCAD. |
| `gen_robot.py` | Générateur d'une version antérieure. La V1.3 n'en reprend que la cellule : convoyeur, bacs, pupitre. |
| `cine_v13.py` | Cinématique de la V1.3 : dimensions, butées, implantation des postes, cycle de tri et changement d'outil. |
| `cinematique.py` | Cinématique de la version antérieure, nécessaire à `gen_robot.py`. |
| `gen_assemblage_v13.py` | Écrit l'assemblage (`11_assemblage.json` : composants, liaisons, engrenages) et les 6 études de mouvement (`12_mouvements.json`). |
| `balayage_v13.py` | Contrôle des interférences en mouvement dans FreeCAD, sur les 232 poses. |
| `couples_v13.py` | Couples statiques sur le cycle et en pire cas. |
| `fabrication_v13.py` | Écrit les 97 STL et le guide d'impression dans `fabrication/`. |
| `nomenclature_v13.py` | Écrit `nomenclature/Nomenclature_V1.3.xlsx`. |
| `liste_composants_v13.py` | Écrit `nomenclature/Liste_des_composants_V1.3.xlsx`, avec les réponses de l'IUT (`reponses_iut_2026-11-30.json`). |
| `construire.py` | Construit le modèle dans NØDE CAD lot par lot, et vérifie chaque lot (volume et nombre de corps). |
| `pipeline_v13.sh` | Enchaîne la construction, l'assemblage, les mouvements et les vues. |
| `rendus_v13.sh` | Rend les vues de présentation. |
| `livrer_v13.sh` | Range les livrables dans le dépôt : modèles, vues, animation, STEP, URDF, nomenclature. |

Les scripts trouvent leurs fichiers à partir de leur propre dossier : on peut cloner le dépôt n'importe où.

### Les étapes

Les lots de `cao/lots_v13/` sont déjà générés. Pour reconstruire seulement le modèle, on peut sauter directement à l'étape 5.

```sh
cd cao

# 1. Générer les lots de commandes (et les données de contrôle) avec FreeCAD
freecadcmd gen_v13.py

# 2. Contrôles facultatifs : interférences en mouvement, puis couples
PAS=2 freecadcmd balayage_v13.py
freecadcmd couples_v13.py

# 3. Assemblage et études de mouvement, avec export des images de l'animation
#    (à relancer après l'étape 2, qui réécrit ces deux lots sans l'animation)
ANIM=anim_v13 freecadcmd gen_assemblage_v13.py

# 4. STL, guide d'impression et tableaux Excel
freecadcmd fabrication_v13.py
python3 nomenclature_v13.py
python3 liste_composants_v13.py

# 5. Construction dans NØDE CAD, assemblage, mouvements et vues
export NODECAD_CLI=/chemin/vers/node-cad-cli   # inutile si node-cad-cli est dans le PATH
./pipeline_v13.sh

# 6. Ranger les livrables dans le dépôt (modele/, docs/images/, nomenclature/, simulation/)
./livrer_v13.sh
```

- **Durée** : la construction des 10 lots a pris environ 25 minutes. L'étape des mouvements (collisions et animation) est longue : environ 2 heures.
- **Reprise** : `./pipeline_v13.sh 5` reprend la construction au lot 5.
- Les sorties de travail (`build_v13/`, `anim_v13/`, `vues_v13/`) et l'export URDF (`simulation/`) ne sont pas suivis par git.

## La Release

Certains fichiers sont trop lourds pour le dépôt. Ils sont joints à la **Release** GitHub de la V1.3 :

| Fichier | Contenu |
|---|---|
| `Simulation_URDF_V1.3.zip` | Export **URDF** du robot (liaisons et butées réelles) et ses 31 maillages STL. Environ 32 Mo, 83 Mo une fois décompressé. Pour une simulation dans ROS, Gazebo, PyBullet, etc. |
| `Fabrication_STL_V1.3.zip` | Les 97 STL et le guide d'impression, en une seule archive, pour les télécharger d'un coup. |

## Crédits

- **SO-ARM102**, bras robot libre de **Robonine** : [github.com/roboninecom/SO-ARM102](https://github.com/roboninecom/SO-ARM102), sous licence **CC BY 4.0**.
  - La V1.3 en reprend **des idées** : la tourelle sur un grand roulement, la pince parallèle guidée sur deux tiges, le PET-CF pour les pièces porteuses, les dentures imprimées pleines, le bras maître freiné, le dossier de fabrication et le protocole d'essais.
  - Elle reprend aussi des **valeurs publiées** pour le SO-ARM102, citées à chaque fois : réglages d'impression, gain de rigidité du PET-CF, effet du recuit, quelques prix de sa nomenclature.
  - **Aucun fichier du SO-ARM102 n'est copié ici.** Toutes les pièces de ce dépôt ont été dessinées pour ce projet.
- Le gabarit du robot s'inspire des proportions d'un robot industriel FANUC LR Mate 200iD, réduites à environ 0,55. Aucune donnée du constructeur n'est utilisée.
- **NØDE CAD** a servi à construire, assembler, animer et vérifier le modèle. **FreeCAD** a servi de modèle de contrôle.

## Auteur et licences

**Projet réalisé en groupe dans le cadre du BUT GMP** (IUT d'Alençon, projet ISC3, groupe CPD 4).

**Les fichiers publiés ici** (CAO, scripts, fichiers de fabrication, images, tableaux) sont de **Matthias Vandewalle**.

Ce dépôt utilise deux licences :

| Quoi | Licence | Fichier |
|---|---|---|
| Les scripts du dossier `cao/` (Python et shell) et les lots de commandes qu'ils produisent | **MIT** | [`LICENSE`](LICENSE) |
| La CAO (`modele/`), les STL et le guide (`fabrication/`), les tableaux (`nomenclature/`), les images et l'animation (`docs/`), et les fichiers de la Release | **CC BY 4.0** | [`LICENSE-CAO`](LICENSE-CAO) |

En clair :

- **Le code (MIT)** : vous pouvez l'utiliser, le modifier et le redistribuer librement. Gardez simplement la mention de copyright et le texte de la licence.
- **La CAO et les images (CC BY 4.0)** : vous pouvez les partager, les modifier et les fabriquer, même pour un usage commercial. Il suffit de **citer l'auteur** (« Matthias Vandewalle, bras robot à changeur d'outil »), de donner un lien vers la licence et de dire si vous avez modifié quelque chose. Résumé de la licence : [creativecommons.org/licenses/by/4.0/deed.fr](https://creativecommons.org/licenses/by/4.0/deed.fr).
