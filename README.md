# VoxSign 

VoxSign est un projet de traduction de la langue des signes basé sur l’intelligence artificielle. L’application capture les mouvements de la main, extrait les repères visuels, stabilise les séquences, puis utilise un modèle de reconnaissance pour transformer les gestes en texte exploitable. Le but est de rendre la communication plus fluide, plus rapide et plus accessible.

## Structure du projet

```txt
VoxSignAI/
├─ api/
│  ├─ admin.py
│  ├─ apps.py
│  ├─ migrations/
│  │  └─ __init__.py
│  ├─ models.py
│  ├─ serializers.py
│  ├─ urls.py
│  └─ views.py
├─ assets/
│  ├─ logo.png
│  └─ tflite_model/
│     ├─ labels.json
│     └─ sign_model.tflite
├─ data/
│  └─ hand_data.csv
├─ lib/
│  ├─ config/
│  │  └─ app_config.dart
│  ├─ screens/
│  │  ├─ home_screen.dart
│  │  ├─ sign_mode_screen.dart
│  │  └─ text_mode_screen.dart
│  ├─ services/
│  │  ├─ ai_service.dart
│  │  ├─ local_dictionnary_service.dart
│  │  ├─ model_manager.dart
│  │  ├─ offline_llm.dart
│  │  ├─ permission_service.dart
│  │  ├─ stream_processor.dart
│  │  ├─ translation_service.dart
│  │  └─ tts_service.dart
│  ├─ utils/
│  │  ├─ model_loader.dart
│  │  └─ sentence_builder.dart
│  └─ widgets/
│     └─ glass_box.dart
├─ main.dart
├─ ml/
│  ├─ deep_model/
│  │  └─ model_lstm.h5
│  ├─ model/
│  │  └─ sign_model.pkl
│  ├─ collect_sequences.py
│  ├─ convert_to_oonx.py
│  ├─ convert_to_tflite.py
│  ├─ labels_ancoded.npy
│  ├─ labels_encoder.pkl
│  ├─ prepare_data.py
│  └─ sentence_data.npy
├─ morosign/
│  ├─ __init__.py
│  ├─ convert_model.py
│  ├─ settings.py
│  ├─ setup_and_run.py
│  └─ urls.py
├─ ui/
│  ├─ history_panel.py
│  ├─ home.py
│  ├─ settings_panel.py
│  ├─ sign_mode.py
│  ├─ splash_screen.py
│  └─ text_mode.py
├─ venv/
├─ voxsign/
│  └─ ai/
│     ├─ __init__.py
│     ├─ camera_worker.py
│     ├─ gemini_service.py
│     ├─ speaker.py
│     ├─ state_machine.py
│     └─ translator.py
├─ utils/
│  ├─ __init__.py
│  ├─ data_set.py
│  ├─ dataset_prepocessing.py
│  ├─ graphs.py
│  ├─ language_manager.py
│  ├─ landmarks.py
│  ├─ sentence_builder.py
│  └─ stabilizer.py
├─ __init__.py
├─ app_core.py
├─ config.py
├─ local_ai_service.py
├─ main.py
├─ manage.py
├─ pubspec.yaml
├─ requirements.txt
├─ full_launcher.bat
├─ launcher_backend_only.bat
├─ launcher_ui_only.bat
├─ run_voxsign.bat
├─ .env
├─ .gitignore
└─ README.md
```

## Ce que fait le projet

VoxSign AI lit la caméra en temps réel, détecte les mains, stabilise les gestes, puis applique un modèle d’IA pour reconnaître la langue des signes.  
Le système peut ensuite afficher le résultat en texte, préparer une phrase, ou passer par les services locaux/IA selon le mode utilisé.  
Le projet a été pensé pour rester simple à exécuter en local tout en gardant une structure propre pour le concours e-ICON World Contest.

## Le principe technique

Le projet repose sur une règle très importante : **20 frames x 84 features**.  
En clair, chaque exemple que le modèle reçoit doit toujours avoir exactement 20 images consécutives, et chaque image doit produire 84 valeurs numériques.  
C’est cette structure fixe qui donne de la stabilité au modèle et évite les erreurs de forme, les séquences incomplètes, ou les prédictions incohérentes.

## Installation

### 1. Créer l’environnement virtuel

```bash
python -m venv venv
```

### 2. Activer l’environnement

Windows :

```bash
venv\Scripts\activate
```

### 3. Installer les dépendances Python

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurer le fichier `.env`

Copiez le fichier `.env` à la racine du projet et renseignez les valeurs nécessaires pour le backend, les chemins de modèles, et les secrets internes.

Les chemins importants doivent rester cohérents avec la structure du projet :

- `ONNX_MODEL_PATH=ml/model_lstm.onnx`
- `LABELS_PATH=ml/labels.npy`

## Ordre d’exécution

Le bon ordre de lancement est le suivant :

### 1. Préparer la base de données Django

```bash
python manage.py makemigrations
python manage.py migrate
```

### 2. Créer un compte administrateur si nécessaire

```bash
python manage.py createsuperuser
```

### 3. Lancer le backend Django

```bash
python manage.py runserver
```

Le backend doit être lancé avant l’interface, car l’application UI s’appuie sur lui pour certaines fonctions de synchronisation et d’historique.

### 4. Lancer l’interface

```bash
python main.py
```

### 5. Lancer les deux ensemble

```bash
full_launcher.bat
```

## Utilisation des scripts IA

### Collecter les données

```bash
python ml/collect_sequences.py
```

Ce script sert à enregistrer les séquences de gestes. Il construit les données d’entraînement en respectant le format attendu par le modèle.

### Préparer les données

```bash
python ml/prepare_data.py
```

Ce script organise et nettoie les données avant l’entraînement.

### Entraîner le modèle LSTM

```bash
python ml/train_lstm.py
```

Ce script entraîne le modèle principal et sauvegarde les fichiers utiles dans `ml/`.

### Convertir en ONNX

```bash
python ml/convert_to_oonx.py
```

Ce script exporte le modèle pour l’inférence rapide.

### Convertir en TFLite

```bash
python ml/convert_to_tflite.py
```

Ce script prépare la version légère pour les usages mobiles ou embarqués.

## Partie mobile / Flutter

Le dossier `lib/` contient l’application Flutter, avec :

- les écrans principaux,
- les services d’IA,
- le gestionnaire de modèle,
- la traduction,
- le TTS,
- et les widgets d’interface.

Le fichier `pubspec.yaml` déclare les dépendances Flutter, les assets et la configuration du projet mobile.

## Backend API

Le dossier `api/` contient le backend Django REST Framework :

- `models.py` définit les données sauvegardées,
- `serializers.py` transforme les objets en JSON,
- `views.py` expose les endpoints,
- `urls.py` connecte les routes,
- `admin.py` permet la gestion dans l’admin Django.

## Fichiers importants

- `full_launcher.bat` : lance backend et interface ensemble.
- `launcher_backend_only.bat` : lance seulement Django.
- `launcher_ui_only.bat` : lance seulement l’interface.
- `run_voxsign.bat` : lance l’application locale si nécessaire.
- `.env` : contient les secrets et les chemins locaux.
- `requirements.txt` : liste les dépendances Python.

## Points à respecter

- Gardez toujours la même structure de séquence : `20 x 84`.
- Ne mélangez pas d’anciens fichiers de données avec le nouveau format.
- Gardez `.env` hors du dépôt Git.
- Vérifiez que les chemins des modèles pointent bien vers les bons fichiers dans `ml/` et `assets/`.
- Lancez d’abord le backend, puis l’interface.

## Dépendances principales

- Python 3.10+
- Django
- Django REST Framework
- TensorFlow
- MediaPipe
- ONNX Runtime
- PyQt6
- Flutter
- OpenCV
