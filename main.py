import os
import json
import time
import urllib.parse
import threading
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from dotenv import load_dotenv

# On garde nos modules existants
from github_client import GitHubClient
from processing_utils import WebScraper, AIProcessor

# --- CLASS POUR REDIRIGER LES PRINTS VERS LA GUI ---
class TextRedirector(object):
    def __init__(self, widget, tag="stdout"):
        self.widget = widget
        self.tag = tag

    def write(self, str):
        self.widget.configure(state="normal")
        self.widget.insert("end", str, (self.tag,))
        self.widget.see("end")
        self.widget.configure(state="disabled")
        # Force l'update visuel immédiat
        self.widget.update_idletasks()

    def flush(self):
        pass

# --- APPLICATION PRINCIPALE ---
class SecondBrainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Second Brain - Batch Processor")
        self.root.geometry("700x550")
        
        # Chargement initial des variables
        load_dotenv()
        self.config = {
            "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN", ""),
            "GITHUB_REPO": os.getenv("GITHUB_REPO", ""),
            "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
            "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY", "")
        }

        # Style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TButton", font=('Helvetica', 10), padding=5)
        self.style.configure("TLabel", font=('Helvetica', 10))
        self.style.configure("Header.TLabel", font=('Helvetica', 12, 'bold'))

        # Création des Onglets
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # --- ONGLET 1 : DASHBOARD ---
        self.tab_dashboard = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_dashboard, text=' Tableau de Bord ')
        self.build_dashboard_tab()

        # --- ONGLET 2 : PARAMÈTRES ---
        self.tab_settings = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_settings, text=' Paramètres ')
        self.build_settings_tab()

        # Redirection de stdout vers la console GUI
        sys.stdout = TextRedirector(self.log_area)

    def build_dashboard_tab(self):
        frame = ttk.Frame(self.tab_dashboard, padding=20)
        frame.pack(fill='both', expand=True)

        # Titre
        ttk.Label(frame, text="Traitement des Notes", style="Header.TLabel").pack(pady=(0, 20))

        # Bouton Start
        self.btn_start = ttk.Button(frame, text="▶ DÉMARRER L'IMPORTATION", command=self.start_processing_thread)
        self.btn_start.pack(fill='x', pady=(0, 15))

        # Zone de Logs
        lbl_log = ttk.Label(frame, text="Journal d'exécution :")
        lbl_log.pack(anchor='w')

        self.log_area = scrolledtext.ScrolledText(frame, state='disabled', height=15, font=('Consolas', 9))
        self.log_area.pack(fill='both', expand=True, pady=5)
        self.log_area.tag_config("stdout", foreground="black")

    def build_settings_tab(self):
        frame = ttk.Frame(self.tab_settings, padding=20)
        frame.pack(fill='both', expand=True)

        ttk.Label(frame, text="Configuration API & GitHub", style="Header.TLabel").pack(pady=(0, 20))

        # Formulaire
        self.entries = {}
        fields = [
            ("GITHUB_TOKEN", "Token GitHub (PAT)"),
            ("GITHUB_REPO", "Dépôt (user/repo)"),
            ("GEMINI_API_KEY", "Clé API Gemini"),
            ("DEEPSEEK_API_KEY", "Clé API DeepSeek")
        ]

        for key, label in fields:
            lbl = ttk.Label(frame, text=label)
            lbl.pack(anchor='w', pady=(5, 0))
            
            ent = ttk.Entry(frame, width=50)
            ent.insert(0, self.config.get(key, ""))
            if "KEY" in key or "TOKEN" in key:
                ent.config(show="*") # Masquer les clés
            ent.pack(fill='x', pady=(0, 5))
            self.entries[key] = ent

        # Bouton Save
        ttk.Button(frame, text="💾 Sauvegarder dans .env", command=self.save_settings).pack(pady=20, fill='x')

    def save_settings(self):
        # Récupérer les valeurs
        env_content = ""
        for key, entry in self.entries.items():
            val = entry.get().strip()
            self.config[key] = val
            os.environ[key] = val # Mettre à jour l'environnement courant
            env_content += f"{key}={val}\n"
        
        # Ecrire dans .env
        try:
            with open(".env", "w") as f:
                f.write(env_content)
            messagebox.showinfo("Succès", "Configuration sauvegardée dans .env !")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de sauvegarder : {e}")

    def start_processing_thread(self):
        # Désactiver le bouton
        self.btn_start.config(state='disabled')
        self.log_area.configure(state='normal')
        self.log_area.delete(1.0, tk.END) # Clear logs
        self.log_area.configure(state='disabled')
        
        # Lancer dans un thread pour ne pas geler l'interface
        threading.Thread(target=self.run_process_logic, daemon=True).start()

    def run_process_logic(self):
        print("--- 🚀 Démarrage Batch Processor ---")
        
        # Recharger les vars d'env pour être sûr
        GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
        REPO_NAME = os.environ.get("GITHUB_REPO")
        INBOX_PATH = "00_Inbox/_drafts"
        NOTES_PATH = "01_Notes"

        if not GITHUB_TOKEN or not REPO_NAME:
            print("❌ Erreur : Config manquante. Allez dans l'onglet Paramètres.")
            self.restore_ui()
            return

        try:
            client = GitHubClient(GITHUB_TOKEN, REPO_NAME)
            # AIProcessor charge os.getenv à l'initialisation, donc c'est bon
            ai_processor = AIProcessor()

            files = client.list_files(INBOX_PATH)
            print(f"📂 {len(files)} brouillon(s) détecté(s).")

            if len(files) == 0:
                print("💤 Aucun fichier à traiter.")

            for file in files:
                if not file.name.endswith(".json"):
                    continue

                print(f"\n⚡ Traitement : {file.name}")
                content_str, sha = client.get_file_content(file.path)
                
                if not content_str: continue
                    
                try:
                    draft = json.loads(content_str)
                except json.JSONDecodeError:
                    print("❌ JSON Corrompu.")
                    continue

                # Extraction
                url = draft.get('url', '')
                user_note = draft.get('note', '')
                model_pref = draft.get('model_pref', 'gemini')

                # 1. Scraping
                scraped_data = {"title": "Note Rapide", "content": "Pas de contenu.", "url": url}
                if url:
                    scraped_data = WebScraper.extract_content(url)
                    scraped_data['url'] = url

                # 2. IA
                markdown_body = ai_processor.generate_note(scraped_data, user_note, model_pref)

                # 3. Formatage Template
                note_id = datetime.now().strftime('%Y%m%d%H%M')
                created_date = datetime.now().strftime('%Y-%m-%d')
                encoded_url = urllib.parse.quote(url) if url else ""
                source_link = f"[{scraped_data['title']}](https://www.google.com/search?q={encoded_url} \"null\")"
                
                final_content = f"""
## id: {note_id} created: {created_date} source: {source_link} tags: [ #second_brain, #{model_pref} ] model: {model_pref}

{markdown_body}
"""
                # 4. Sauvegarde
                safe_title = "".join([c for c in scraped_data['title'] if c.isalnum() or c in (' ', '-', '_')]).strip()
                safe_title = safe_title.replace(" ", "_")[:50]
                if not safe_title: safe_title = f"Note_{note_id}"
                
                filename = f"{created_date}_{safe_title}.md"
                full_path = f"{NOTES_PATH}/{filename}"

                if client.create_file(full_path, final_content, message=f"Processed by {model_pref}"):
                    client.delete_file(file.path, sha)
                    print(f"✅ Note créée : {filename}")
                else:
                    print("⚠️ Erreur sauvegarde GitHub.")

        except Exception as e:
            print(f"❌ Erreur critique : {e}")

        print("\n--- 🏁 Terminé ---")
        self.restore_ui()

    def restore_ui(self):
        # Réactiver le bouton (doit être fait dans le thread principal idéalement, mais tkinter gère bien ça généralement)
        self.btn_start.config(state='normal')

if __name__ == "__main__":
    root = tk.Tk()
    app = SecondBrainApp(root)
    root.mainloop()