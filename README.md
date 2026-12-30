<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-dark-mobile.svg" />
  <source media="(max-width: 600px)" srcset="assets/hero-light-mobile.svg" />
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
  <img src="assets/hero-light.svg" width="100%" alt="Ange-Morija Kouamenan. Point cloud of a loaded truck, 13.1 m long, coloured by height." />
</picture>

<sub>A truck seen by two laser scanners: 3,752 points, coloured by height. Processed with my <a href="https://github.com/Ange-Morija/Profile_sanner">LiDAR project</a>, drawn by <a href="scripts/build_header.py">this script</a>.</sub>

I'm a civil engineer who came to buildings through surveying. I measure structures, turn the measurements into models, and build the tools that help people run them.

Since November 2026 I have worked at **Artelia**, near Paris, on the performance of building operations and maintenance: technical audits, maintenance contracts, and what the data says once a building is in use. On my own time I run **Geodemy**, a small studio for point clouds and BIM.

[LinkedIn](https://www.linkedin.com/in/kouamenan-ange-morija/) &nbsp;&nbsp; [Lire en français](README.fr.md)

## Code you can read

### [bimpy](https://github.com/Ange-Morija/bimpy)

A Python command line for IFC building models. It counts elements, exports properties and the spatial tree, processes folders in batch and merges models.

```sh
python bim.py counts model.ifc
python bim.py extract model.ifc --classes IfcWall,IfcDoor
```

### [LiDAR vehicle profiles](https://github.com/Ange-Morija/Profile_sanner)

Merges the sweeps of two laser scanners into a 3D point cloud, then measures the length, width and height of each vehicle. The truck above is number 21 of 29.

### [BIM viewer](https://github.com/Ange-Morija/3d_model_viewer)

Opens building models in the browser with Autodesk Platform Services. Extensions add data tables, histograms and construction phasing.

## In progress

These are personal projects, independent of my employer. Their code is private for now.

| Project | What it is | Stage |
| :--- | :--- | :--- |
| **Geodemy** | Point cloud processing, 2D plans, scan-to-BIM, flatness checks and training, delivered remotely | Active |
| **Point Cloud Toolkit** | Web tool for surveyors: clean, segment, measure and compare scans, then export to IFC or CSV | In development |
| **Môya** | Pocket learning assistant for secondary-school students in Africa. It runs offline and helps them reason | Prototype |
| **Mon Pays Vert** | Environmental observatory for Yamoussoukro, combining satellite vegetation data and field sensors | Pilot being designed |
| **Éclairer la ville intelligente** | A two-volume book for engineers on public lighting and connected cities | Being written |

## What I work with

| Field | Tools and methods |
| :--- | :--- |
| Surveying and 3D capture | Total station, GNSS, laser scanning, photogrammetry, CloudCompare, Register 360, Metashape |
| BIM and CAD | Revit, IFC, Navisworks, AutoCAD, AutoLISP, Covadis |
| Maps | QGIS, ArcGIS, PostGIS |
| Software | Python, JavaScript, TypeScript, React, Node.js, PostgreSQL, Docker |
| Sensors and control | ESP32, Raspberry Pi, MQTT, InfluxDB, Grafana, DALI, tunnel lighting control |

I'm currently studying energy measurement and verification, building automation, and how language models can extract data from tender documents with a person checking the result.

## How I got here

| When | What |
| :--- | :--- |
| Since Nov 2026 | Building operations and maintenance engineer, Artelia |
| 2026 | Project manager, road tunnel lighting: control systems, luminance sensors, commissioning |
| 2022 to 2026 | Surveying engineer, then business manager, QUARTA: laser scanning, plans, BIM models |
| 2021 to 2022 | Surveyor, structural monitoring, SOCOTEC Monitoring |

I studied civil engineering at ESTP Paris and digital twins at École des Ponts ParisTech, where my final project was the digital twin of a railway station.

I'm Ivorian and live in France. In the long run I want to design these systems at the scale of a city, in Côte d'Ivoire and across West Africa.

If you work on point clouds, BIM, building operations or smart cities, [write to me on LinkedIn](https://www.linkedin.com/in/kouamenan-ange-morija/).
