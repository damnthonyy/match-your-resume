# Match Your Resume — ATS Gap Analyzer (POC)

Outil CLI personnel qui compare un CV à une fiche de poste et produit un rapport de gap :
score de couverture, mots-clés présents/manquants, et suggestions de reformulation honnêtes
(jamais d'invention d'expérience ou de compétence absente du CV).

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # puis coller votre clé API Anthropic dans .env
```

Récupérer une clé API sur [console.anthropic.com](https://console.anthropic.com).

## Utilisation

```bash
python main.py --resume Curriculum-Antoine__En.pdf --job samples/sample_job_posting.txt
```

Options :
- `--resume, -r` : chemin vers le CV (`.pdf`, `.docx`, `.txt`) — requis
- `--job, -j` : chemin vers le fichier texte de la fiche de poste — requis
- `--output, -o` : chemin du rapport markdown (défaut : `reports/report_<timestamp>.md`)
- `--model` : modèle Claude à utiliser (défaut : `claude-sonnet-5`)
- `--verbose, -v` : affiche le JSON intermédiaire et l'usage de tokens

## Comment fournir une fiche de poste

Collez le texte intégral de l'offre dans un fichier `.txt` (voir `samples/sample_job_posting.txt`
pour un exemple).

## Confidentialité

Le contenu du CV et de la fiche de poste sont envoyés à l'API Anthropic pour analyse.
Adapté à un usage personnel ; ne pas utiliser avec des CV contenant des informations
sensibles sans en avoir conscience.

## Limites de ce POC

- Le score de correspondance est un proxy de couverture de mots-clés, pas une garantie
  de passage des filtres ATS réels.
- Aucune compétence n'est jamais inventée : si une exigence n'est pas couverte par le CV,
  elle est marquée "missing", jamais comblée artificiellement.
- Pas de scraping d'URL pour les fiches de poste — copier-coller le texte dans un fichier `.txt`.
