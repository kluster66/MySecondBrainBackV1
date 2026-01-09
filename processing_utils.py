import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
from openai import OpenAI  # Client standard pour DeepSeek aussi
import os
import json

# --- SCRAPER (Inchangé, robuste) ---
class WebScraper:
    @staticmethod
    def extract_content(url):
        print(f"🌍 Scraping de : {url}")
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            title = soup.title.string if soup.title else "Sans titre"
            text = soup.get_text(separator='\n')
            lines = (line.strip() for line in text.splitlines())
            clean_text = '\n'.join(line for line in lines if line)
            
            return {
                "title": title.strip(),
                "content": clean_text[:12000] # DeepSeek a une grosse fenetre de contexte
            }
        except Exception as e:
            print(f"⚠️ Erreur scraping : {e}")
            return {"title": "Erreur Scraping", "content": f"Impossible d'accéder à l'URL. Erreur: {str(e)}"}

# --- IA CLIENT MULTI-MODELES ---
class AIProcessor:
    def __init__(self):
        # 1. Config Gemini
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-2.5-flash') # Modèle spécifié dans Template Note.md

        # 2. Config DeepSeek (Via client OpenAI compatible)
        self.deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        if self.deepseek_key:
            self.deepseek_client = OpenAI(
                api_key=self.deepseek_key, 
                base_url="https://api.deepseek.com"
            )

    def _build_prompt(self, content_data, user_note):
        """Construit le prompt unique basé sur le Template Note.md"""
        return f"""
        Rôle : Tu es l'architecte de mon "Second Brain".
        
        Tâche : Transforme le contenu brut ci-dessous en une note Markdown structurée.
        
        Entrées :
        - URL Source : {content_data.get('url', 'N/A')}
        - Titre : {content_data.get('title')}
        - Mes Notes Contextuelles : {user_note}
        - Contenu Brut : {content_data.get('content')}
        
        Format de Sortie (Strict Markdown) :
        Ne mets pas de ```markdown au début. Remplis juste ce template :

        # {content_data.get('title')}

        ## Résumé Exécutif
        [Synthèse dense et structurée du contenu]

        ## Points Clés
        - [Point 1]
        - [Point 2]
        
        ## Contenu Brut / Notes
        [Si mes notes contextuelles existent, mets-les ici. Sinon, extraits des citations clés du texte]

        ## Liens externes
        [Liste des liens pertinents trouvés dans le texte, formatés en markdown]
        """

    def generate_note(self, content_data, user_note, model_pref="gemini"):
        prompt = self._build_prompt(content_data, user_note)
        print(f"🧠 Appel IA vers : {model_pref.upper()}...")

        try:
            # BRANCHE DEEPSEEK (Coder/Structure)
            if model_pref == "deepseek":
                if not self.deepseek_key:
                    return "❌ Erreur: Clé API DeepSeek manquante (.env)."
                
                response = self.deepseek_client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "Tu es un expert en synthèse technique."},
                        {"role": "user", "content": prompt},
                    ],
                    stream=False
                )
                return response.choices[0].message.content

            # BRANCHE GEMINI (Vitesse/Contexte)
            elif model_pref == "gemini":
                if not self.gemini_key:
                    return "❌ Erreur: Clé API Gemini manquante (.env)."
                
                response = self.gemini_model.generate_content(prompt)
                return response.text
            
            # BRANCHE CLAUDE (Non implémenté dans requirements, fallback Gemini)
            elif model_pref == "claude":
                return "⚠️ Claude non configuré. Utilise DeepSeek ou Gemini pour le moment."

            else:
                return f"❌ Modèle '{model_pref}' inconnu."

        except Exception as e:
            return f"❌ Erreur critique IA : {e}"