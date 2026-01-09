# 🧠 Second Brain - Batch Processor

**Second Brain Backend** est une application Desktop permettant d'automatiser la capture et la structuration de vos notes dans votre second cerveau (type Obsidian) via GitHub.

L'application transforme des liens web (URLs) ou des notes rapides en documents Markdown structurés et enrichis par l'IA, avant de les envoyer directement dans votre coffre (vault) GitHub.

## ✨ Fonctionnalités

- **Extraction Web** : Scrape automatiquement le contenu des pages web à partir d'une URL.
- **Intelligence Artificielle** : Utilise Gemini ou DeepSeek pour synthétiser et structurer l'information.
- **Intégration GitHub** : Envoie vos notes traitées directement sur votre dépôt GitHub.
- **Interface Graphique** : Console de suivi en temps réel et gestion simplifiée des paramètres.
- **Traitement par Lot** : Traite automatiquement tous les brouillons en attente dans votre dossier `_drafts`.

## 🛠️ Technologies Utilisées

- **Python** (Cœur de l'application)
- **Tkinter** (Interface graphique)
- **GitHub API** (via `PyGithub`)
- **Google Gemini API** & **DeepSeek API** 
- **BeautifulSoup4** (Scraping)

## 🚀 Installation & Utilisation

### Prérequis
- Un token GitHub (Personal Access Token).
- Une clé API pour Gemini ou DeepSeek.
- Un dépôt GitHub dédié à votre "Second Brain".

### Guide Rapide
1. **Cloner le dépôt** ou télécharger l'exécutable.
2. **Configurer** vos clés API dans l'onglet "Paramètres" de l'application.
3. **Placer vos brouillons** au format JSON dans `00_Inbox/_drafts` sur votre dépôt GitHub.
4. **Lancer l'importation** via le bouton dédié.

> [!TIP]
> Pour une installation complète sous Windows en tant qu'application native, consultez notre [Guide d'Installation détaillé](GUIDE_INSTALLATION.md).

## 📄 Licence
Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.
