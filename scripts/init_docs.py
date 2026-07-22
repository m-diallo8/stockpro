"""Initialiser la documentation et la formation"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.docs.models import DocumentationCategory, DocumentationArticle, VideoTutorial, FAQ
from apps.accounts.models import User

admin = User.objects.filter(role='ADMIN').first()

# === CATÉGORIES ===
categories = {
    'demarrage': DocumentationCategory.objects.create(name='Démarrage rapide', icon='bi-rocket', description='Premiers pas avec STOCKPRO', order=1, created_by=admin),
    'produits': DocumentationCategory.objects.create(name='Gestion des Produits', icon='bi-box', description='Créer et gérer vos produits', order=2, created_by=admin),
    'stock': DocumentationCategory.objects.create(name='Gestion des Stocks', icon='bi-boxes', description='Entrées, sorties, inventaires', order=3, created_by=admin),
    'ventes': DocumentationCategory.objects.create(name='Ventes et Clients', icon='bi-cart', description='Point de vente, facturation', order=4, created_by=admin),
    'achats': DocumentationCategory.objects.create(name='Achats et Fournisseurs', icon='bi-truck', description='Commandes, réceptions', order=5, created_by=admin),
    'compta': DocumentationCategory.objects.create(name='Comptabilité', icon='bi-calculator', description='Journal, bilan, caisse', order=6, created_by=admin),
}

# === ARTICLES ===
articles_data = [
    ('demarrage', 'Première connexion', 'premiere-connexion', 'bi-box-arrow-in-right', """# Première connexion à STOCKPRO
Pour vous connecter :
1. Ouvrez votre navigateur et accédez à l'URL de STOCKPRO
2. Entrez votre nom d'utilisateur et mot de passe
3. Cliquez sur "Se connecter"
Si vous avez oublié votre mot de passe, cliquez sur "Mot de passe oublié ?" pour le réinitialiser."""),
    ('demarrage', 'Interface principale', 'interface-principale', 'bi-layout-wtf', """# L'interface de STOCKPRO
L'interface se compose de :
- **Barre latérale** : Navigation entre les modules
- **Barre supérieure** : Recherche, notifications, profil
- **Tableau de bord** : Vue d'ensemble des activités"""),
    ('produits', 'Créer un produit', 'creer-produit', 'bi-plus-circle', """# Créer un nouveau produit
1. Allez dans Produits > Nouveau produit
2. Remplissez les informations :
   - Nom du produit
   - Code-barres (optionnel)
   - Catégorie, marque, unité
   - Prix d'achat et prix de vente
   - Stock minimum et maximum
3. Cliquez sur "Créer le produit"
Le SKU sera généré automatiquement."""),
    ('produits', 'Importer des produits', 'importer-produits', 'bi-upload', """# Importer des produits en masse
1. Allez dans Produits > Importer
2. Téléchargez le modèle CSV
3. Remplissez vos produits dans le fichier
4. Importez le fichier
Format accepté : CSV (séparateur point-virgule)"""),
    ('stock', 'Faire une entrée de stock', 'entree-stock', 'bi-box-arrow-in-down', """# Enregistrer une entrée de stock
1. Allez dans Stock > Entrée de stock
2. Sélectionnez le produit
3. Choisissez l'entrepôt
4. Indiquez la quantité
5. Cliquez sur "Enregistrer l'entrée"
Le stock sera automatiquement mis à jour."""),
    ('stock', 'Faire un inventaire', 'inventaire', 'bi-clipboard-check', """# Réaliser un inventaire physique
1. Allez dans Stock > Ajustement
2. Sélectionnez le produit et l'entrepôt
3. Saisissez la quantité réelle comptée
4. Indiquez la raison de l'ajustement
5. Cliquez sur "Enregistrer"
L'écart sera automatiquement calculé."""),
    ('ventes', 'Utiliser le Point de Vente', 'point-de-vente', 'bi-cart-fill', """# Le Point de Vente (POS)
1. Cliquez sur le bouton POS dans le tableau de bord
2. Recherchez ou scannez les produits
3. Ajoutez au panier
4. Sélectionnez le client (optionnel)
5. Choisissez le mode de paiement
6. Cliquez sur "Encaisser"
Le ticket sera généré automatiquement."""),
    ('ventes', 'Créer une facture', 'creer-facture', 'bi-receipt', """# Créer une facture
1. Allez dans Factures > Nouvelle facture
2. Sélectionnez le client
3. Ajoutez les articles
4. Vérifiez les montants
5. Cliquez sur "Émettre la facture"
6. Téléchargez le PDF ou envoyez par email"""),
    ('compta', 'Gérer la caisse', 'gerer-caisse', 'bi-cash', """# Gestion de la caisse
1. Allez dans Comptabilité > Caisse
2. Pour un encaissement : sélectionnez "Entrée"
3. Pour un décaissement : sélectionnez "Sortie"
4. Saisissez le montant et la description
5. Le solde se met à jour automatiquement"""),
]

for cat_key, title, slug, icon, content in articles_data:
    DocumentationArticle.objects.create(
        category=categories[cat_key], title=title, slug=slug, icon=icon, content=content, created_by=admin
    )

# === VIDÉOS ===
videos_data = [
    ('Présentation de STOCKPRO', 'Découvrez l\'interface et les fonctionnalités principales', 'https://youtube.com/watch?v=example1', '5:30', 'BEGINNER', 'Général'),
    ('Créer ses premiers produits', 'Apprenez à créer et organiser vos produits', 'https://youtube.com/watch?v=example2', '8:15', 'BEGINNER', 'Produits'),
    ('Le Point de Vente en action', 'Maîtrisez le POS pour des ventes rapides', 'https://youtube.com/watch?v=example3', '12:00', 'INTERMEDIATE', 'Ventes'),
    ('Gestion avancée des stocks', 'Inventaires, transferts et valorisation', 'https://youtube.com/watch?v=example4', '15:45', 'ADVANCED', 'Stock'),
]

for title, desc, url, duration, level, module in videos_data:
    VideoTutorial.objects.create(title=title, description=desc, video_url=url, duration=duration, level=level, module=module, created_by=admin)

# === FAQ ===
faqs_data = [
    ('Comment réinitialiser mon mot de passe ?', 'Allez sur la page de connexion et cliquez sur "Mot de passe oublié ?". Suivez les instructions envoyées par email.', 'Démarrage'),
    ('Comment ajouter un nouvel utilisateur ?', 'Seul l\'administrateur peut créer des utilisateurs. Allez dans Paramètres > Utilisateurs > Nouvel Utilisateur.', 'Administration'),
    ('Que faire en cas de stock négatif ?', 'Faites un ajustement de stock pour corriger la quantité. Allez dans Stock > Ajustement.', 'Stock'),
    ('Comment exporter mes données ?', 'Allez dans Rapports, choisissez le rapport souhaité, puis cliquez sur "Export CSV" ou "Export Excel".', 'Rapports'),
    ('Puis-je utiliser STOCKPRO sur mon téléphone ?', 'Oui ! STOCKPRO est une PWA. Ouvrez le site dans Chrome et cliquez sur "Installer" dans la barre d\'adresse.', 'Technique'),
]

for question, answer, category in faqs_data:
    FAQ.objects.create(question=question, answer=answer, category=category, created_by=admin)

print("✅ Documentation initialisée avec succès !")