# Bras robot 5 axes à changeur d'outil, piloté par un bras maître

![Animation : tri d'une pièce puis changement d'outil, piloté par le bras maître](docs/images/Animation_V1.3_tri_et_changement_outil.gif)

*Les 6 phases du cycle, bout à bout : prise de la pièce, transport vers le bac, dépose, rangement de la pince 1, trajet vers la pince à mors larges, départ avec celle-ci. Tout est piloté par le seul bras maître. Version vidéo : [MP4](docs/images/Animation_V1.3_tri_et_changement_outil.mp4).*

## Le projet en deux phrases

Une cellule de tri lit l'étiquette RFID de chaque pièce sur un convoyeur. Un bras robot 5 axes la dépose dans le bon bac ; il change seul d'outil grâce à un changeur à 3 mors et à un connecteur magnétique, avec deux pinces et un poussoir rangés sur des râteliers.

Un petit **bras maître** (« mimic ») pilote le robot en direct : on le bouge à la main, le robot copie ses gestes.

C'est un projet ISC3 du **BUT GMP d'Alençon** (groupe CPD 4, « Bras de robot »). Ce dépôt contient la **version V1.3, mise à jour le 25/12/2026** : la CAO complète, les fichiers d'impression, les nomenclatures et les scripts qui fabriquent le modèle.

> **Où en est le projet au 25/12/2026.** La conception est finie et contrôlée sur ordinateur. 37 pièces sur 123 sont imprimées. **Rien n'est encore monté, et aucun essai réel n'a été fait** : voir les [limites connues](#limites-connues).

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
| **La cellule complète.** Robot, convoyeur, bacs, râteliers, pupitre, bras maître et son écran tactile. | **Vue de dessus.** Tous les postes tiennent entre −82° et +82° autour du robot. |
| ![Robot](docs/images/03_robot.png) | ![Robot côté courroies](docs/images/04_robot_cote_courroies.png) |
| **Le robot**, avec la pince à mors larges. Gabarit d'un robot industriel réduit. | **De l'autre côté.** Les carters cachent les courroies GT2 de l'épaule et du coude. |
| ![Poignet et changeur](docs/images/05_poignet_changeur.png) | ![Râteliers](docs/images/06_rateliers.png) |
| **Poignet et changeur d'outil.** La pince 1 est montée ; ses mors glissent sur deux tubes Ø6. | **Les râteliers.** Le poussoir et la pince 1 attendent sur leur fourche ; celle du milieu est vide. |
| ![Bras maître](docs/images/07_bras_maitre.png) | ![Écorché du robot](docs/images/08_ecorche_robot.png) |
| **Le bras maître.** Même structure que le robot, à l'échelle 0,6. L'écran tactile est à sa gauche. | **Écorché.** Coques transparentes : servos, arbres creux, roulements et câblage. |
| ![Écorché côté courroies](docs/images/09_ecorche_cote_courroies.png) | ![Écran tactile](docs/images/10_ecran_tactile.png) |
| **Écorché, l'autre côté.** Poulies de 20 et 60 dents, régulateurs et cartes. | **L'écran tactile**, dans son boîtier. Il montre l'état des 6 capteurs du bras maître. |

Les couleurs sont celles du dessin. En vrai, toutes les pièces s'impriment en PLA noir.

## Contenu du dépôt

```
.
├── README.md                ce fichier
├── LICENSE                  licence MIT des scripts (dossier cao/)
├── LICENSE-CAO              licence CC BY 4.0 de la CAO, des STL, des images et des tableaux
├── cao/                     scripts qui génèrent et contrôlent la V1.3 (FreeCAD + NØDE CAD)
│   └── lots_v13/            lots de commandes NØDE CAD déjà générés, et données de contrôle
├── modele/                  modèle NØDE CAD (.nodecad) et export STEP
├── fabrication/             guide d'impression
│   ├── STL/                 132 STL rangés par sous-ensemble
│   └── poses/               la pose de chaque pièce sur le plateau, en images
├── nomenclature/            nomenclature et liste des composants (Excel)
└── docs/images/             vues, animation GIF et MP4
```

| Fichier | Contenu |
|---|---|
| [`modele/Cellule_V1.3_pose_origine.nodecad`](modele/Cellule_V1.3_pose_origine.nodecad) | Modèle assemblé, tous les axes à 0 (bras vertical, outil horizontal). |
| [`modele/Cellule_V1.3_avec_etudes_de_mouvement.nodecad`](modele/Cellule_V1.3_avec_etudes_de_mouvement.nodecad) | Même modèle, avec les 6 études de mouvement du cycle. |
| [`modele/Cellule_V1.3.step`](modele/Cellule_V1.3.step) | Export STEP (AP242) de toute la cellule, lisible par la plupart des logiciels de CAO. |
| [`fabrication/Guide_impression_V1.3.md`](fabrication/Guide_impression_V1.3.md) | Réglages, pose, supports et finition de chaque pièce ; cotes à mesurer avant d'imprimer. |
| [`fabrication/STL/`](fabrication/STL/) | 123 pièces à imprimer et 9 patins à découper dans du caoutchouc, en 10 dossiers. |
| [`nomenclature/Nomenclature_V1.3.xlsx`](nomenclature/Nomenclature_V1.3.xlsx) | Toutes les pièces dessinées : matière, procédé, masse, et pourquoi une pièce n'est pas imprimée. |
| [`nomenclature/Liste_des_composants_V1.3.xlsx`](nomenclature/Liste_des_composants_V1.3.xlsx) | Tout ce qu'il faut réunir : composants, articles et prix relevés, câblage, visserie, place de chaque composant. |
| [`docs/images/`](docs/images/) | Les 10 vues ci-dessus et l'animation (GIF et MP4). |
| [`cao/`](cao/) | Les scripts de génération (voir [plus bas](#régénérer-la-cao-avec-les-scripts)). |

**Ouvrir les fichiers**

- **Pour regarder vite : le fichier STEP.** Il s'ouvre dans FreeCAD, SolidWorks, Fusion, Creo, etc.
- **Avec l'historique de construction : les `.nodecad`**, dans **NØDE CAD 0.61 ou plus récent**. À l'ouverture, le logiciel recalcule les 2 813 opérations du modèle :
  - dans le navigateur, sans compte ni installation ([node-os.fr/cad/app](https://node-os.fr/cad/app)) : environ une demi-heure, en gardant l'onglet au premier plan ;
  - avec l'application compilée depuis son [code source](https://github.com/matthias037/node-cad) : environ une minute sur un Mac récent. Il n'y a pas encore d'installateur pour cette version.

## L'histoire des versions

Le robot a connu quatre versions en une semaine, fin novembre 2026. La quatrième a ensuite été corrigée pendant tout le mois de décembre.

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
- **J5 passe dans l'axe du poignet**.
- **Le changeur est corrigé** : coin de 6° qui tire l'outil, entonnoir de capture, pointe de centrage, fin de course en série avec l'identification de l'outil, ressort éjecteur.
- **Les râteliers deviennent flottants** : la plaque outil repose librement sur une fourche en entonnoir.
- **Les pinces** : pignon et deux crémaillères, 8 mm de course par mors, 46 mm d'ouverture.

### V1.2 : un nouveau changeur à 3 mors

- **Pourquoi** : le groupe a proposé un changeur plus simple, sans billes, ni goupilles, ni contacts dorés à acheter.
- **Le principe** : un servo fait tourner un **disque à cames**. Ses 3 rainures en spirale poussent **3 mors** vers le centre.
- Les mors, taillés à 45°, entrent dans 3 encoches de la **queue de l'outil**. Ils le centrent, bloquent sa rotation et le tirent contre la face du changeur.
- **Il tient sans courant** : la spirale n'est inclinée que de 8,4°, moins que l'angle de frottement (environ 11°).
- **Un connecteur magnétique** apporte le courant à l'outil. Ses aimants guident aussi le dernier millimètre.
- **La plaque outil** a des rainures fermées : la fourche du râtelier la retient quand le bras repart.
- **Bilan** : 166 corps, 84 % des pièces mécaniques imprimées (74 % avant), achats estimés à 446 €.

### V1.3 : les idées du SO-ARM102 et le matériel réel de l'IUT

- **Pourquoi** : rendre le bras plus rigide et plus facile à fabriquer, en reprenant des idées du bras libre [SO-ARM102](https://github.com/roboninecom/SO-ARM102) de Robonine.
- **La tourelle tourne sur un grand roulement 6812** (60 × 78 × 10). Il remplace deux roulements 6806 et un palier.
- **Les mors des pinces glissent sur 2 tubes aluminium Ø6.** La course passe à 15 mm par mors : 60 mm d'ouverture au lieu de 46.
- **Les pièces porteuses sont renforcées** (6 parois, 35 % de remplissage) et **les dentures imprimées pleines**.
- **Le bras maître est léger et freiné** : il garde sa pose quand on le lâche.
- **Un dossier de fabrication complet et un protocole d'essais chiffré**, sur le modèle de ceux du SO-ARM102.
- **Puis l'IUT a répondu à notre liste de besoins** : il n'avait ni servos Parallax, ni Arduino Nano. Les **8 servos sont donc des MG996R**, et **une seule Arduino Mega** pilote tout.
- **Ajustement** : la pince est plus haute. Le bras rentre donc à 140 mm de l'axe (au lieu de 170) avant de pivoter vers un râtelier, et les râteliers reculent de 10 mm.
- **Non repris du SO-ARM102**, faute de servos adaptés : les très grandes courses, la caméra de poignet et l'apprentissage par imitation.

### Les corrections de décembre

La première version de ce dépôt datait du 1er décembre. Des pièces ne se montaient pas, d'autres patinaient : **les anciens fichiers ne doivent plus être imprimés.**

| Date | Ce qui a changé |
|---|---|
| 05/12 | **Points de fixation partout** : écrous M3 glissés dans des fentes et vis taraudées dans le plastique, sans insert à chaud. Chemin des câbles ouvert de la Mega jusqu'à l'outil. Le changeur s'ouvre par l'avant. |
| 08/12 | **Calculs refaits.** Moyeux qui prennent vraiment la cannelure des servos, courroies aux longueurs du commerce, compensateur redessiné autour d'un ressort qui s'achète. |
| 10/12 | **Tout en PLA noir** : plus de PETG, de PET-CF ni de TPU. Mors, poulies et corps du compensateur redessinés pour s'imprimer sans défaut. |
| 11/12 | **Un passage pour le câble de chaque servo.** |
| 12/12 | **Bras maître refait** : articulations sur roulements 608, joints toriques qui freinent, un capteur par axe. Il passe de 7 à 19 pièces. |
| 22/12 | **Revue complète de la mécanique.** Arbres J2 et J3 en plusieurs pièces et poignet en deux parties, sinon rien ne se montait. Vraies dents sur les petites poulies, jeu de J1 réduit de 2,75° à 0,52°, mors guidés sur 20 mm au lieu de 5, fixations du convoyeur et du pupitre. |
| 23/12 | **Une place pour chaque composant**, aux cotes de l'article choisi. Câbles suivis sur toute la course : les nappes en spirale, impossibles à monter, laissent la place à un faisceau dans l'axe de J1 et à une boucle autour de J5. Connecteur magnétique à 4 contacts. |
| 24/12 | **Écran tactile** à côté du bras maître. Montage rejoué étape par étape, avec les outils. |
| 25/12 | **Visserie posée et contrôlée dans la CAO** : 364 vis, écrous et rondelles. Deux erreurs trouvées sur le convoyeur, et corrigées. |

## La cellule et le cycle

La cellule tient sur un plateau de **870 × 890 mm**. Elle comprend :

- **le robot 5 axes**, au centre ;
- **un convoyeur** à bande, entraîné par un petit moteur pas à pas, avec un **lecteur RFID** et un capteur infrarouge ;
- **3 bacs de tri** (rouge, jaune, bleu), pour 3 pièces chacun ;
- **3 râteliers** : la pince 1, la pince à mors larges et le poussoir ;
- **un pupitre** : écran LCD, boutons, arrêt d'urgence, interrupteur général, sélecteur AUTO / MIMIC ;
- **le bras maître**, avec un **écran tactile** à sa gauche ;
- **un bloc d'alimentation 12 V**, calé dans un coin.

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

Les 8 servos sont des **MG996R** (11 kg·cm à 6 V, 55 g).

| Axe | Transmission | Butées de la CAO | Course dans les 6 phases | Course demandée au servo |
|---|---|---|---|---|
| J1 (base) | Engrenage 40/40 dents (1:1), tourelle sur roulement 6812 | ±85° | 139° | 168° |
| J2 (épaule) | Courroie GT2 20 → 60 dents (3:1) et ressort compensateur, 2 roulements 6806 | −15° à +45° | 40° | 155° |
| J3 (coude) | Courroie GT2 20 → 60 dents (3:1), 2 roulements 6806 | −15° à +45° | 42° | 164° |
| J4 (tangage du poignet) | Prise directe, roulement 6803 | −60° à +120° | 31° | 100° |
| J5 (rotation de l'outil) | Prise directe dans l'axe, roulement 6806 | ±90° | 90° | 135° |
| Verrou du changeur | Pignon 24 dents sur couronne frontale 56 dents | 126° au pignon | 126° | 141° |
| Pinces (un servo chacune) | Pignon 12 dents et 2 crémaillères | 15 mm par mors | 15 mm par mors | 159° |

- Les butées et les courses de J1 à J5 sont celles de l'axe. Pour J2 et J3, le servo tourne 3 fois plus.
- **La course demandée au servo** couvre tous les postes, plus une réserve pour le calage sur la cannelure. Celle d'un MG996R varie de 120° à 180° selon l'exemplaire : on mesure chaque servo et on garde les plus grandes courses pour J1, J3 et les pinces.
- **Deux butées à respecter dans le programme** : J2 à −12° (la tige du compensateur touche à −13,5°) et J4 à 87° (le poignet touche à 90°).
- **Dimensions** : axe J2 à 180 mm du plateau, bras de 180 mm, avant-bras de 180 mm.
- **Tous les câbles du robot passent à l'intérieur**, par les arbres creux.

### Les courroies 3:1

- L'épaule et le coude sont entraînés par des **courroies GT2 fermées** de 6 mm : **200 mm** pour J2 (entraxe 58,6 mm) et **300 mm** pour J3 (entraxe 109,3 mm).
- Une poulie de **20 dents** sur le servo entraîne une poulie de **60 dents** sur l'axe : le couple est multiplié par 3, et la course divisée par 3.
- Toutes les poulies sont imprimées, avec de vraies dents GT2. La poulie de 60 dents se monte sur le bout à 6 pans de l'arbre creux, par 4 vis.
- **Tension** : les oreilles du servo laissent environ ±0,7 mm de réglage.

### Le ressort compensateur

- Il est entre la tourelle et le bras, dans un tube imprimé. Il tire sur une manivelle clavetée sur l'arbre J2, décalée de 63,5° vers l'arrière.
- C'est un **ressort de traction du commerce** : fil Ø1,4, Ø extérieur 10,9, environ 57 mm de long, 1,5 N/mm.
- Pendant le cycle, il ramène le couple de pesanteur de l'épaule de **2,19 à 0,47 N·m**.
- **Il est indispensable** : sans lui, la pire pose demanderait 109 % du couple du servo.
- Trois trous (à 13, 18 et 23 mm du pivot) règlent la tension selon la longueur du ressort reçu. Avec 57 mm, prendre celui à 13 mm.

### La tourelle et son roulement 6812

- Un seul roulement **6812-2RS (60 × 78 × 10 mm)** porte toute la tourelle. Il est logé dans le dessus de l'embase.
- **Bague extérieure** : tenue par 4 vis radiales dans le capot. **Bague intérieure** : serrée entre une cale de 1,2 mm et une bague d'arrêt.
- Il est plus rigide au basculement que deux petits roulements.
- **Les câbles passent au centre** : 10 fils souples, qui se tordent simplement dans l'axe de J1.

### Le changeur d'outil

- **Le boîtier** fait environ Ø85 × 40 mm. Il est porté par le rotor de J5 et se ferme à l'avant par une flasque vissée.
- **Le mécanisme** :
  - le servo de verrou fait tourner un **pignon de 24 dents** ;
  - ce pignon engrène sur une **couronne à denture frontale de 56 dents**, taillée sous le **disque à cames** ;
  - quand le pignon tourne de 126°, le disque tourne de 54° ;
  - le disque porte **3 rainures en spirale**. Chacune guide le téton d'un mors, qui avance ou recule de 3 mm.
- **L'outil** porte une **queue** de Ø20 avec 3 encoches à 120°. Le bout des mors, à 45°, entre dans ces encoches.
- Les mors **centrent** l'outil, **bloquent sa rotation** et le **tirent** contre la face du changeur. C'est cette face plane qui positionne l'outil.
- **Il tient sans courant** : la spirale est inclinée de 8,4°, sous l'angle de frottement (environ 11°). Le programme amène le servo en position, puis coupe son signal. Il ne doit jamais forcer en butée : les dents casseraient.
- **La capture** : un entonnoir conique (de Ø27 à Ø20,6) rattrape ±3 mm de décalage.
- **Le courant** : un **connecteur magnétique à 4 contacts** (6 V, masse, signal du servo, identification), 2 A par contact.
- **La sécurité** : un poussoir touché par le disque à cames est en série avec la résistance d'identification. Une identification valide prouve donc que l'outil est verrouillé. La pince n'est alimentée qu'après.

### Les pinces et les râteliers

- **Deux pinces** : la pince 1 et la pince à mors larges. Le troisième outil est un **poussoir passif**, sans servo.
- Chaque pince a son propre MG996R, couché dans le corps de pince. Un **pignon de 12 dents** entraîne **2 crémaillères**, une par mors : les mors s'écartent ou se serrent ensemble.
- Les mors **coulissent sur 2 tubes aluminium Ø6 × 4**, guidés sur 20 mm. Course de 15 mm par mors, soit **60 mm d'ouverture**.
- **Serrage** : une consigne de position, à 20 % du couple au plus. Le courant reste sous 1 A, sous la limite du connecteur. Servo bloqué, le pignon casserait.
- Les deux pinces utilisent la même sortie servo : seul l'outil accroché reçoit le signal.
- **Les râteliers** : la plaque outil a deux rainures fermées et se pose sur une fourche en entonnoir, avec 2,6 mm de jeu vertical. Quand le bras repart, la fourche retient l'outil contre l'attraction de l'aimant. Un capteur Hall dit si l'outil est rangé.

### Le bras maître

- Il a **la même structure que le robot**, à l'échelle **0,6**, et suit les mêmes angles.
- Chaque articulation tourne sur un **roulement 608**. Un **joint torique 8 × 2** la freine : le bras garde sa pose quand on le lâche. Un élastique compense son poids.
- Ses 5 articulations et sa gâchette portent chacune un **capteur magnétique AS5600**.
- La gâchette commande la pince : relâchée, la pince est ouverte ; pressée à fond, elle est fermée.
- Un **bouton de couplage** (homme mort) sur la poignée : le robot ne suit que si on l'appuie.

## L'électronique

Une seule **Arduino Mega 2560**, dans l'embase, pilote toute la cellule. L'écran tactile a sa propre carte, une Arduino Uno R4 WiFi : il montre et demande, mais ne commande aucun servo. Sans lui, le robot marche quand même.

| Où | Ce qu'il y a | Ce qu'il alimente ou commande |
|---|---|---|
| Table | Bloc 12 V 10 A, fusible 5 A à moins de 10 cm du bloc | Pupitre |
| Pupitre | Interrupteur général, relais 30 A commandé par l'arrêt d'urgence, écran LCD, boutons, driver du convoyeur | 3 fils vers l'embase : 12 V permanent, 12 V puissance, masse |
| Embase | Mega et sa carte d'extension ; 2 régulateurs « 4A » : 6 V et 7,4 V | 6 V : J1 et moteur du convoyeur. 7,4 V : Mega et Uno R4 de l'écran |
| À gauche du bras maître | Écran tactile et son Arduino Uno R4 WiFi | Liaison par 2 fils avec la Mega |
| Axe de J1 | Faisceau de 10 fils souples : 2 fils 20 AWG et 8 fils 28 AWG | 12 V, masse, 6 signaux servo (J2 à J5, verrou, pince), identification de l'outil, commande de l'outil |
| Tourelle | Régulateur « 6A » sur 6 V | J2, J3 |
| Avant-bras | Régulateur « 6A » sur 6 V, MOSFET de l'outil | J4, J5, verrou, outil |
| Autour de J5 | Boucle de 8 fils souples 28 AWG | Verrou, outil, identification |

- **Arrêt d'urgence** : le relais coupe le 12 V des servos. La Mega est branchée avant lui et reste allumée. Attention, l'avant-bras descend quand les servos sont coupés.
- **Mode MIMIC** : la Mega lit les 6 capteurs en moins de 1 ms. Le servo suit à la trame suivante (20 ms).
- **La Mega suffit** : 7 servos, 8 entrées analogiques sur 16, une trentaine de broches numériques sur 54.
- **Le reste de la cellule** : lecteur RFID RC522, capteur infrarouge, moteur pas à pas 28BYJ-48 du convoyeur, écran LCD 16 × 2, boutons, LED.
- **Le câblage fil par fil**, avec les longueurs à couper, est dans la [liste des composants](nomenclature/Liste_des_composants_V1.3.xlsx), feuilles « Câblage » et « Câbles en mouvement ».

Le programme Arduino n'est pas dans ce dépôt. Il est écrit, mais n'a tourné qu'en simulation.

## Les couples calculés

Couples statiques de pesanteur, avec le poids réel des pièces d'après le tranchage et une charge de **100 g** au point de prise. Les effets dynamiques ne sont pas comptés. Le bras mobile pèse **1,46 kg** au-dessus de l'épaule, charge comprise.

| Axe | Au joint, pendant le cycle | Au joint, pire pose | Au servo, cycle / pire pose | Part du couple du MG996R, cycle / pire pose |
|---|---|---|---|---|
| J2 (courroie 3:1 et ressort) | 0,47 N·m (2,19 sans ressort) | 1,56 N·m (3,34 sans ressort) | 0,17 / 0,55 N·m | 15 % / 51 % |
| J3 (courroie 3:1) | 1,37 N·m | 2,04 N·m | 0,48 / 0,72 N·m | 45 % / 66 % |
| J4 (direct) | 0,02 N·m | 0,63 N·m | 0,02 / 0,63 N·m | 2 % / 58 % |

- La **pire pose** est le bras tendu en butée. Elle n'arrive pas pendant le tri.
- **Le coude est le plus chargé** : 45 % pendant le cycle. L'essai d'échauffement dira si ce régime tient dans la durée.
- **La structure n'est pas la limite** (moins de 1 MPa dans les coques). Ce sont les dentures, les servos et le jeu.
- **J1 : accélération limitée à 2,5 rad/s²** (143°/s²), pour ménager les dents.
- **Précision attendue** au point outil : ±3 à 5 mm, à cause de la zone morte des servos et du jeu de J1 (0,52°).

Le calcul est dans [`cao/calculs_v13.py`](cao/calculs_v13.py), et ses résultats dans [`cao/lots_v13/calculs.json`](cao/lots_v13/calculs.json).

## La fabrication

**Règle du projet : tout ce qui s'imprime sans perte de fonction est imprimé.**

- **123 pièces imprimées, toutes en PLA** : environ 3,2 kg avec les supports, soit 4 bobines de 1 kg, et 80 heures sur une Bambu Lab P1S.
- **Aucun insert à chaud** : des écrous M3 glissés dans des fentes, et des vis taraudées dans des avant-trous de Ø2,5.
- **9 petites pièces souples** (patins et embout) se découpent dans du caoutchouc.
- **À lire avant d'imprimer** : le [guide d'impression](fabrication/Guide_impression_V1.3.md). Il montre la pose de chaque pièce et donne les cotes des vrais composants à mesurer d'abord, surtout celles du servo.

| Réglage | Pour | Pièces |
|---|---|---|
| Plein, 100 % | Pignons, petites poulies, disque à cames, mors | 14 |
| 6 parois, 35 % | Arbres, grandes poulies, entretoises, compensateur, plaques outil, fourches | 19 |
| 4 parois, 25 % | Coques, capot, poignet, corps de pince, poussoir | 21 |
| 3 parois, 15 % | Carters, bras maître, potences, cellule | 69 |

### Ce qui reste du commerce

Hors électronique, **41 pièces** ne sont pas imprimées. Chacune a une raison, notée dans la nomenclature.

| Pièce | Nombre | Pourquoi |
|---|---|---|
| Roulements (8 × 608, 1 × 6803, 5 × 6806, 1 × 6812) | 15 | Rigidité et durée de vie des articulations |
| Patins et embout en caoutchouc | 9 | Il faut une matière souple |
| Joints toriques 8 × 2 et élastique du bras maître | 6 | Pièces élastiques |
| Tubes aluminium Ø6 × 4, longueur 86 mm | 4 | Guidage des mors : il faut une tige bien droite et qui glisse |
| Courroies GT2 et bande du convoyeur | 3 | Elles doivent plier sans s'allonger |
| Étiquettes de couleur | 3 | Papier ou vinyle à coller |
| Plateau support | 1 | 870 × 890 mm, trop grand pour une imprimante |

S'y ajoutent **le ressort du compensateur et la visserie** : 259 vis, 52 écrous et 53 rondelles. Ils ne sont pas dessinés dans les fichiers publiés, mais ils sont comptés dans la [liste des composants](nomenclature/Liste_des_composants_V1.3.xlsx), feuille « Visserie ».

## La nomenclature et le budget

- [`nomenclature/Nomenclature_V1.3.xlsx`](nomenclature/Nomenclature_V1.3.xlsx) : **250 pièces** en 139 références. Pour chaque pièce : matière, procédé, masse, imprimée ou non, et pourquoi. **123 pièces mécaniques sur 164 sont imprimées (75 %).**
- [`nomenclature/Liste_des_composants_V1.3.xlsx`](nomenclature/Liste_des_composants_V1.3.xlsx) : tout ce qu'il faut réunir, avec les quantités, un article précis pour chaque besoin et son prix.
  - Les lignes **vertes** sont fournies par l'IUT (servos, cartes Arduino, etc.).
  - Les autres sont **à acheter : environ 304 €**, port, taxes, vis et filament compris.
  - Les lignes **orange** sont probablement à l'IUT, à vérifier : environ 80 € de plus si elles manquent.
- **Budget demandé : environ 335 €**, soit 304 € d'achats et 10 % d'imprévus.
- **Les prix ont été relevés du 23 au 25/12/2026.** Ils changent vite : les relire avant d'acheter.

## Ce qui a été vérifié

Tout a été contrôlé **sur ordinateur**. Les scripts de ce dépôt refont les contrôles marqués ✔ ; les autres ont été faits dans le projet, et seul leur résultat est donné ici.

| Contrôle | Résultat au 25/12/2026 |
|---|---|
| ✔ Géométrie | 250 corps, tous valides et d'un seul solide |
| ✔ Points de fixation | Au moins 1,2 mm de matière autour de chaque fente d'écrou et de chaque avant-trou |
| ✔ Interférences à l'arrêt | Aucune |
| ✔ Interférences en mouvement | Aucune sur les 6 phases, changement d'outil et compensateur compris |
| ✔ Trajets de câbles | 29 sur 29 libres, aux vrais diamètres |
| ✔ Sortie du câble des servos | 8 sur 8 libres |
| ✔ Double calcul | Chaque corps est construit dans FreeCAD et dans NØDE CAD : même volume, lot par lot |
| ✔ Collisions en mouvement dans NØDE CAD | Aucune. Le plus grand recouvrement est de 0,06 mm, entre des pièces qui se touchent ou engrènent |
| Visserie | 364 éléments posés à leur vraie taille : aucun ne touche une autre pièce, à l'arrêt ni en mouvement |
| Montage | 74 mouvements de pose simulés, vis comprises : aucun ne bute, et un outil atteint chaque vis |
| Place des composants | 95 composants poussés dans 6 directions : chacun est arrêté par son logement ou par une fixation |
| Câbles en mouvement | 11 passages d'articulation suivis sur toute la course : aucun fil pincé |
| Impression | 132 STL fermés. Les 123 pièces à imprimer ont été tranchées sans avertissement |

## Les essais à mener

Les essais de rigidité, de jeu, de répétabilité, d'échauffement et de courant reprennent [ceux publiés pour le SO-ARM102](https://github.com/roboninecom/SO-ARM102/blob/main/docs/specifications.md), adaptés à ce bras. Les autres lui sont propres.

| Essai | Méthode | Ce qu'on attend |
|---|---|---|
| Rigidité | Bras tendu à l'horizontale, 300 g au point outil, comparateur sous la pince. D'abord avec des cales imprimées à la place des servos, puis avec les servos. | Flèche de quelques millimètres |
| Jeu de la base | Comparateur à 300 mm de l'axe, J1 tenu, on pousse dans les deux sens | Jeu au point outil sous ±2 mm |
| Répétabilité | 30 retours sur une même pose, comparateur | ±3 à 5 mm d'après le calcul ; à réduire en approchant toujours du même côté |
| Échauffement | Cycle de tri en boucle 15 min avec 100 g, thermomètre sur J2, J3, J4 | Boîtiers sous 55 °C |
| Course des servos | Chaque MG996R balayé de butée en butée, rapporteur sur le palonnier | Les plus grandes courses réservées à J1 (168°), J3 (164°) et aux pinces (159°) |
| Courant | Pince ampèremétrique sur le 12 V pendant le cycle, puis sur le 6 V de l'outil pendant un serrage | Moyenne et crête relevées ; outil sous 1 A en serrage |
| Changeur | 100 changements d'outil, arrachement au peson, contrôle du connecteur magnétique | Plus de 98 % de réussite, arrachement d'au moins 50 N |
| Latence du mode MIMIC | Vidéo à 240 images/s du maître et du robot | Moins de 50 ms pour des gestes jusqu'à 100 °/s |

## Limites connues

- **Rien n'est monté ni essayé.** Les ajustements serrés, la course des servos et la portée du lecteur RFID restent à vérifier sur de vraies pièces.
- **Les cotes des composants viennent des fiches de vente.** Deux MG996R n'ont pas toujours les mêmes : les mesurer avant d'imprimer (tableau dans le [guide](fabrication/Guide_impression_V1.3.md)).
- **Le PLA est rigide mais cassant.** Les dentures cassent si un servo se bloque. Il ramollit vers 55 °C et se déforme lentement sous une charge permanente.
- **Les couples sont statiques.** La vitesse réelle reste limitée par les servos.
- **L'accrochage d'un outil demande moins de 1 mm d'erreur**, alors que la répétabilité attendue est de ±3 à 5 mm. Les entonnoirs et le flottement des fourches sont là pour l'absorber : c'est le premier point à essayer.
- **La force de l'aimant** du connecteur doit rester faible devant ce que la fourche peut retenir.

## Régénérer la CAO avec les scripts

Le modèle n'est pas dessiné à la main : il est **généré par des scripts Python**. Chaque opération crée la pièce deux fois, dans FreeCAD (pour calculer volumes et masses) et sous forme de commandes pour NØDE CAD. On peut donc tout reconstruire, ou modifier une cote et relancer.

### Ce qu'il faut

- **FreeCAD 1.x** (`freecadcmd`) : pour les générateurs, les contrôles et les STL.
- **Python 3** avec **openpyxl** : pour la nomenclature.
- **NØDE CAD 0.61 ou plus récent** et son outil en ligne de commande `node-cad-cli` : [github.com/matthias037/node-cad](https://github.com/matthias037/node-cad).
- **ffmpeg** : pour l'animation.
- **macOS ou Linux** : les lanceurs sont des scripts `bash`. Ils n'ont été essayés que sur macOS.

### Les étapes

```sh
cd cao

# 1. Générer la CAO dans FreeCAD et la contrôler ; écrit aussi les 132 STL et la nomenclature
export FREECADCMD=/chemin/vers/freecadcmd      # inutile s'il est dans le PATH, ou dans /Applications sur Mac
./verifier_v13.sh

# 2. La construire dans NØDE CAD : 10 lots, assemblage, études de mouvement, collisions, vues
export NODE_CAD_CLI=/chemin/vers/node-cad-cli  # inutile s'il est dans le PATH
./pipeline_v13.sh

# 3. Ranger les livrables dans le dépôt (modele/, docs/images/, simulation/)
./livrer_v13.sh
```

- **Durée** sur un Mac à 11 cœurs : moins de 4 minutes pour l'étape 1, environ 25 minutes pour l'étape 2.
- **Reprise** : `./pipeline_v13.sh 5` reprend la construction au lot 5, et `./pipeline_v13.sh 11` à l'assemblage.
- Les lots de `cao/lots_v13/` sont déjà générés : pour reconstruire seulement le modèle, l'étape 1 est inutile.
- Les sorties de travail (`build_v13/`, `anim_v13/`, `vues_v13/`) et l'export URDF (`simulation/`) ne sont pas suivis par git.
- **Essayé le 25/12/2026** sur une copie neuve de ce dossier : les 22 fichiers de lots, les 132 STL et les 10 vues ressortent identiques. Le modèle NØDE CAD se reconstruit avec les mêmes volumes, sans collision.

### Les scripts de `cao/`

| Script | Rôle |
|---|---|
| `verifier_v13.sh` | Étape 1 : enchaîne la génération, tous les contrôles FreeCAD, les STL et la nomenclature. S'arrête à la première erreur. |
| `gen_v13.py` | Générateur principal de la V1.3 : écrit les lots de commandes NØDE CAD dans `lots_v13/`, avec le volume et le nombre de corps attendus. **C'est là que se changent les cotes.** |
| `gen_lib.py` | Petit langage de construction : chaque opération produit la commande NØDE CAD et la même géométrie dans FreeCAD. |
| `gen_robot.py`, `cinematique.py` | Générateur et cinématique d'une version antérieure. La V1.3 n'en reprend que la cellule : convoyeur, bacs, pupitre. |
| `cine_v13.py` | Cinématique de la V1.3 : dimensions, butées, implantation des postes, cycle de tri et changement d'outil. |
| `interferences_v13.py`, `balayage_v13.py`, `balayage.sh` | Interférences à l'arrêt, puis en mouvement. |
| `cables_v13.py`, `sorties_servos_v13.py` | Trajets de câbles, et sortie du câble de chaque servo. |
| `calculs_v13.py` | Masses, couples, ressort, courroies, engrenages. |
| `gen_assemblage_v13.py` | Écrit l'assemblage (composants, liaisons, engrenages) et les 6 études de mouvement. |
| `fabrication_v13.py` | Écrit les 132 STL et la liste des réglages d'impression. |
| `nomenclature_v13.py` | Écrit `nomenclature/Nomenclature_V1.3.xlsx`. |
| `pipeline_v13.sh` | Étape 2 : enchaîne `construire.py`, l'assemblage, `mouvements_v13.py`, `analyse_r12.py` et `vues_v13.py`. |
| `construire.py` | Construit le modèle dans NØDE CAD lot par lot, et vérifie chaque lot (volume et nombre de corps). |
| `mouvements_v13.py`, `analyse_r12.py` | Études de mouvement et recherche des collisions dans NØDE CAD, puis tri des résultats. |
| `vues_v13.py` | Rend les 10 vues de présentation. |
| `livrer_v13.sh` | Étape 3 : range modèles, vues, animation et STEP dans le dépôt, et l'export URDF dans `simulation/`. |
| `lancer_fc.py` | Lance un script dans `freecadcmd` : `SCRIPT=gen_v13.py freecadcmd lancer_fc.py`. |

Les scripts trouvent leurs fichiers à partir de leur propre dossier : on peut cloner le dépôt n'importe où. Le guide d'impression et la liste des composants, eux, ne sont pas régénérés par ces scripts.

## La Release

Deux archives sont jointes à la [dernière Release](https://github.com/matthias037/bras-robot-changeur-outil/releases/latest) :

| Fichier | Contenu |
|---|---|
| `Fabrication_STL_V1.3.zip` | Les 132 STL, le guide d'impression et les images de pose, pour tout télécharger d'un coup. |
| `Simulation_URDF_V1.3.zip` | Export **URDF** du robot (liaisons et butées réelles) et ses maillages STL. Environ 63 Mo, 168 Mo une fois décompressé. Pour une simulation dans ROS, Gazebo, PyBullet, etc. |

La Release du 1er décembre reste en ligne pour l'historique. **Ne plus imprimer ses fichiers.**

## Crédits

- **SO-ARM102**, bras robot libre de **Robonine** : [github.com/roboninecom/SO-ARM102](https://github.com/roboninecom/SO-ARM102), plans sous licence **CERN-OHL-P 2.0**, documentation sous **CC BY 4.0**.
  - La V1.3 en reprend **des idées** : la tourelle sur un grand roulement, la pince parallèle guidée sur deux tiges, les pièces porteuses renforcées, les dentures imprimées pleines, le bras maître freiné, le dossier de fabrication.
  - Elle reprend aussi **une partie du protocole d'essais** et le point de départ des réglages d'impression.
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
