# Guide de démarrage rapide - Application Accounting

## Installation initiale

### 1. Créer l'environnement virtuel (première fois seulement)

```bash
python3 -m venv accounting
source accounting/bin/activate
pip install -r requirements.txt
```

### 2. Initialiser PostgreSQL (première fois seulement)

```bash
# Installer PostgreSQL si nécessaire
sudo apt install postgresql postgresql-contrib

# Initialiser la base de données
./scripts/init_postgres.sh
```

### 3. Créer le schéma de la base de données (première fois seulement)

```bash
python scripts/setup_db.py
```

## Utilisation quotidienne

### Lancer l'application

```bash
./scripts/run_app.sh
```

Puis ouvrez votre navigateur sur : http://localhost:8501

### Arrêter l'application

Appuyez sur `Ctrl+C` dans le terminal

## Résolution de problèmes

### "ModuleNotFoundError: No module named 'streamlit'"

Votre environnement virtuel n'est pas activé. Utilisez `./scripts/run_app.sh` au lieu de lancer streamlit directement.

### "role accounting_user does not exist"

Exécutez :
```bash
./scripts/init_postgres.sh
```

### "could not connect to server"

PostgreSQL n'est pas démarré :
```bash
sudo systemctl start postgresql
```

### Port 8501 déjà utilisé

Une instance de streamlit tourne déjà. Trouvez et arrêtez-la :
```bash
ps aux | grep streamlit
kill <PID>
```

## Structure des commandes

| Commande | Description |
|----------|-------------|
| `./scripts/init_postgres.sh` | Initialise PostgreSQL (une seule fois) |
| `python scripts/setup_db.py` | Crée le schéma de la base (une seule fois) |
| `./scripts/run_app.sh` | Lance l'application |
| `source accounting/bin/activate` | Active l'environnement virtuel |
| `deactivate` | Désactive l'environnement virtuel |
| `pytest` | Lance les tests (avec env activé) |

## Fichiers importants

- `.env` - Configuration de la base de données
- `requirements.txt` - Liste des dépendances Python
- `scripts/schema.sql` - Schéma de la base de données
