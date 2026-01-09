import os
import base64
from github import Github, GithubException

class GitHubClient:
    def __init__(self, token, repo_name):
        """
        Initialise la connexion GitHub.
        :param token: Personal Access Token (PAT)
        :param repo_name: Format 'username/repo'
        """
        self.github = Github(token)
        try:
            self.repo = self.github.get_repo(repo_name)
            print(f"✅ Connecté au dépôt : {self.repo.full_name}")
        except Exception as e:
            print(f"❌ Erreur de connexion au dépôt : {e}")
            raise

    def list_files(self, folder_path):
        """Liste tous les fichiers d'un dossier donné."""
        try:
            contents = self.repo.get_contents(folder_path)
            # On ne garde que les fichiers (pas les sous-dossiers)
            files = [c for c in contents if c.type == "file"]
            return files
        except GithubException as e:
            if e.status == 404:
                return []
            print(f"⚠️ Erreur lors du listing des fichiers : {e}")
            return []

    def get_file_content(self, file_path):
        """Récupère et décode le contenu d'un fichier."""
        try:
            file_content = self.repo.get_contents(file_path)
            return file_content.decoded_content.decode('utf-8'), file_content.sha
        except Exception as e:
            print(f"❌ Impossible de lire {file_path}: {e}")
            return None, None

    def create_file(self, path, content, message="Add new note"):
        """Crée un nouveau fichier sur le dépôt."""
        try:
            self.repo.create_file(path, message, content)
            print(f"📝 Fichier créé : {path}")
            return True
        except GithubException as e:
            print(f"❌ Erreur création fichier {path}: {e}")
            return False

    def delete_file(self, path, sha, message="Delete processed draft"):
        """Supprime un fichier (utilisé pour nettoyer les drafts)."""
        try:
            self.repo.delete_file(path, message, sha)
            print(f"🗑️ Fichier supprimé : {path}")
            return True
        except GithubException as e:
            print(f"❌ Erreur suppression fichier {path}: {e}")
            return False