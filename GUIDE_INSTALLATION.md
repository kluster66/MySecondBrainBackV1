💿 Guide d'Installation Windows

Ce guide explique comment transformer votre script Python en une véritable application Windows et l'ajouter à votre menu Démarrer.

Étape 1 : Générer l'Exécutable (.exe)

Assurez-vous d'être dans le dossier du projet.

Double-cliquez sur le fichier build.bat que vous venez de créer.

Une fenêtre noire va s'ouvrir et travailler pendant environ 1 à 2 minutes.

À la fin, elle affichera "SUCCÈS". Appuyez sur une touche pour fermer.

Vous avez maintenant un nouveau dossier dist/ contenant votre fichier SecondBrain_Backend.exe.

Étape 2 : Installation "Propre"

Nous allons déplacer l'application dans un endroit permanent.

Créez un dossier où vous voulez stocker l'application.

Exemple : C:\Users\VotreNom\Documents\Apps\SecondBrain

Copiez le fichier SecondBrain_Backend.exe (depuis le dossier dist) vers ce nouveau dossier.

TRÈS IMPORTANT : Copiez également votre fichier .env (celui qui contient vos clés API) dans ce même dossier, juste à côté de l'exe.

Pourquoi ? L'application a besoin de lire vos clés. Comme elle est isolée dans un .exe, elle cherche le fichier .env juste à côté d'elle.

Étape 3 : Ajouter au Menu Démarrer

Pour avoir un lanceur accessible en tapant "Second Brain" dans Windows :

Faites un Clic-Droit sur votre fichier SecondBrain_Backend.exe.

Choisissez "Épingler au menu Démarrer".

Alternative (Raccourci Bureau) :

Clic-Droit sur l'exe > Envoyer vers > Bureau (créer un raccourci).

Vous pouvez renommer ce raccourci "Cerveau IA" et changer son icône via Clic-Droit > Propriétés > Changer d'icône.

🚀 Utilisation

Désormais, pour traiter vos notes :

Cliquez sur votre icône dans le menu Démarrer.

L'interface graphique s'ouvre (sans fenêtre noire de terminal).

Cliquez sur "DÉMARRER L'IMPORTATION".

C'est fini ! Votre Backend est maintenant une application Windows native.