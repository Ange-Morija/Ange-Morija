<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-dark-mobile.svg" />
  <source media="(max-width: 600px)" srcset="assets/hero-light-mobile.svg" />
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
  <img src="assets/hero-light.svg" width="100%" alt="Ange-Morija Kouamenan. Nuage de points d’un camion chargé, long de 13,1 m, coloré selon la hauteur." />
</picture>

<sub>Un camion vu par deux scanners laser : 3 752 points, colorés selon la hauteur. Traité avec mon <a href="https://github.com/Ange-Morija/Profile_sanner">projet LiDAR</a>, dessiné par <a href="scripts/build_header.py">ce script</a>.</sub>

Ma formation est le génie civil, et c'est la topographie qui m'a fait entrer dans le bâtiment. Je mesure des ouvrages, je transforme ces mesures en modèles et je développe les outils qui aident à les exploiter.

Depuis novembre 2026, je travaille chez **Artelia**, près de Paris, sur la performance de l'exploitation-maintenance des bâtiments : audits techniques, marchés de maintenance, et ce que disent les données une fois le bâtiment en service. À titre personnel, je développe **Geodemy**, une petite structure consacrée aux nuages de points et au BIM.

[LinkedIn](https://www.linkedin.com/in/kouamenan-ange-morija/) &nbsp;&nbsp; [Read in English](README.md)

## Du code à lire

### [bimpy](https://github.com/Ange-Morija/bimpy)

Un outil Python en ligne de commande pour les maquettes IFC. Il compte les éléments, exporte les propriétés et l'arbre spatial, traite des dossiers entiers et fusionne des maquettes.

```sh
python bim.py counts maquette.ifc
python bim.py extract maquette.ifc --classes IfcWall,IfcDoor
```

### [Profils de véhicules au LiDAR](https://github.com/Ange-Morija/Profile_sanner)

Fusionne les passes de deux scanners laser en un nuage de points 3D, puis mesure la longueur, la largeur et la hauteur de chaque véhicule. Le camion ci-dessus est le numéro 21, sur 29.

### [Visionneuse BIM](https://github.com/Ange-Morija/3d_model_viewer)

Ouvre des maquettes de bâtiments dans le navigateur avec Autodesk Platform Services. Des extensions ajoutent tableaux de données, histogrammes et phasage de chantier.

## En cours

Ce sont des projets personnels, indépendants de mon employeur. Leur code est privé pour l'instant.

| Projet | En bref | Avancement |
| :--- | :--- | :--- |
| **Geodemy** | Traitement de nuages de points, plans 2D, scan-to-BIM, contrôle de planéité et formation, à distance | En activité |
| **Point Cloud Toolkit** | Outil web pour géomètres : nettoyer, segmenter, mesurer et comparer des scans, puis exporter en IFC ou CSV | En développement |
| **Môya** | Assistant d'apprentissage de poche pour les élèves du secondaire en Afrique. Il fonctionne hors connexion et les aide à raisonner | Prototype |
| **Mon Pays Vert** | Observatoire environnemental pour Yamoussoukro, qui croise la végétation vue par satellite et des capteurs de terrain | Pilote en conception |
| **Éclairer la ville intelligente** | Un livre en deux tomes pour ingénieurs, sur l'éclairage public et la ville connectée | En écriture |

## Mes outils

| Domaine | Outils et méthodes |
| :--- | :--- |
| Topographie et capture 3D | Station totale, GNSS, scan laser, photogrammétrie, CloudCompare, Register 360, Metashape |
| BIM et DAO | Revit, IFC, Navisworks, AutoCAD, AutoLISP, Covadis |
| Cartographie | QGIS, ArcGIS, PostGIS |
| Logiciel | Python, JavaScript, TypeScript, React, Node.js, PostgreSQL, Docker |
| Capteurs et commande | ESP32, Raspberry Pi, MQTT, InfluxDB, Grafana, DALI, commande d'éclairage de tunnel |

Je me forme en ce moment à la mesure et vérification des économies d'énergie, à la gestion technique du bâtiment, et à l'extraction de données de DCE par des modèles de langage, avec validation humaine.

## Mon parcours

| Période | Poste |
| :--- | :--- |
| Depuis nov. 2026 | Ingénieur en exploitation-maintenance du bâtiment, Artelia |
| 2026 | Chef de projets, éclairage de tunnels routiers : automatismes, capteurs de luminance, mises en service |
| 2022 à 2026 | Ingénieur géomètre puis chargé d'affaires, QUARTA : scan laser, plans, maquettes BIM |
| 2021 à 2022 | Géomètre, suivi d'ouvrages, SOCOTEC Monitoring |

J'ai étudié le génie civil à l'ESTP Paris et les jumeaux numériques à l'École des Ponts ParisTech, avec pour projet de fin d'études le jumeau numérique d'une gare.

De nationalité ivoirienne, je vis en France. À terme, je veux concevoir ces systèmes à l'échelle d'une ville, en Côte d'Ivoire et en Afrique de l'Ouest.

Si vous travaillez sur les nuages de points, le BIM, l'exploitation des bâtiments ou la ville intelligente, [écrivez-moi sur LinkedIn](https://www.linkedin.com/in/kouamenan-ange-morija/).
