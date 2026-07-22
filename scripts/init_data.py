"""
Script d'initialisation des données de test pour STOCKPRO.
Exécution : python manage.py shell < scripts/init_data.py
Ou : python scripts/init_data.py
"""
import os
import sys
import django
from datetime import date, timedelta
from decimal import Decimal
import random

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.accounts.models import User, Company
from apps.products.models import Category, Brand, Unit, Product
from apps.inventory.models import Warehouse, StockItem, StockMovement
from apps.suppliers.models import Supplier
from apps.customers.models import Customer
from apps.purchases.models import PurchaseOrder, PurchaseItem, PurchasePayment
from apps.sales.models import Sale, SaleItem, SalePayment
from apps.invoices.models import Invoice, InvoiceItem
from apps.accounting.models import Account, Journal, AccountingEntry, AccountingLine, CashRegister, CashMovement
from django.utils import timezone


def clear_data():
    """Supprimer toutes les données existantes."""
    print("🗑️  Suppression des données existantes...")
    
    models_order = [
        AccountingLine, AccountingEntry, Journal,
        CashMovement, CashRegister,
        InvoiceItem, Invoice,
        SalePayment, SaleItem, Sale,
        PurchasePayment, PurchaseItem, PurchaseOrder,
        StockMovement, StockItem, Warehouse,
        Product, Category, Brand, Unit,
        Customer, Supplier,
        User, Company
    ]
    
    for model in models_order:
        try:
            model.objects.all().delete()
            print(f"   ✓ {model.__name__} supprimé")
        except:
            pass
    
    print("✅ Données supprimées.\n")


def create_company():
    """Créer l'entreprise."""
    company, created = Company.objects.get_or_create(
        name="STOCKPRO SARL",
        defaults={
            'legal_form': 'SARL',
            'registration_number': 'RCCM-2024-B-12345',
            'tax_id': '123456789',
            'email': 'contact@stockpro.com',
            'phone': '+223 20 20 20 20',
            'address': 'ACI 2000, Rue 123',
            'city': 'Bamako',
            'country': 'Mali',
            'currency': 'FCFA',
            'currency_symbol': 'FCFA',
        }
    )
    print(f"✅ Entreprise : {company.name}\n")
    return company


def create_users(company):
    """Créer les utilisateurs par rôle."""
    users_data = [
        {'username': 'admin', 'email': 'admin@stockpro.com', 'password': 'Admin2024!', 'first_name': 'Admin', 'last_name': 'Système', 'role': 'ADMIN', 'phone': '+223 70 00 00 01'},
        {'username': 'gestionnaire', 'email': 'gestionnaire@stockpro.com', 'password': 'Gestion2024!', 'first_name': 'Amadou', 'last_name': 'Coulibaly', 'role': 'MANAGER', 'phone': '+223 70 00 00 02'},
        {'username': 'caissier', 'email': 'caissier@stockpro.com', 'password': 'Caisse2024!', 'first_name': 'Fatoumata', 'last_name': 'Diallo', 'role': 'CASHIER', 'phone': '+223 70 00 00 03'},
        {'username': 'magasinier', 'email': 'magasinier@stockpro.com', 'password': 'Magasin2024!', 'first_name': 'Moussa', 'last_name': 'Traoré', 'role': 'STOREKEEPER', 'phone': '+223 70 00 00 04'},
        {'username': 'comptable', 'email': 'comptable@stockpro.com', 'password': 'Compta2024!', 'first_name': 'Mariam', 'last_name': 'Keita', 'role': 'ACCOUNTANT', 'phone': '+223 70 00 00 05'},
        {'username': 'commercial', 'email': 'commercial@stockpro.com', 'password': 'Commerc2024!', 'first_name': 'Ibrahim', 'last_name': 'Sissoko', 'role': 'SALESPERSON', 'phone': '+223 70 00 00 06'},
        {'username': 'auditeur', 'email': 'auditeur@stockpro.com', 'password': 'Audit2024!', 'first_name': 'Aminata', 'last_name': 'Doumbia', 'role': 'AUDITOR', 'phone': '+223 70 00 00 07'},
    ]
    
    users = {}
    for data in users_data:
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'email': data['email'],
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'role': data['role'],
                'phone': data['phone'],
                'company': company,
                'is_active': True,
            }
        )
        if created:
            user.set_password(data['password'])
            user.save()
        users[data['role']] = user
        print(f"   ✓ {data['first_name']} {data['last_name']} ({data['role']})")
    
    print(f"✅ {len(users)} utilisateurs créés.\n")
    return users


def create_categories():
    """Créer les catégories de produits."""
    from django.utils.text import slugify
    
    categories_data = [
        {'name': 'Alimentation', 'icon': 'bi-basket', 'description': 'Produits alimentaires'},
        {'name': 'Boissons', 'icon': 'bi-cup', 'description': 'Boissons et jus'},
        {'name': 'Électronique', 'icon': 'bi-phone', 'description': 'Appareils électroniques'},
        {'name': 'Quincaillerie', 'icon': 'bi-tools', 'description': 'Matériel de quincaillerie'},
        {'name': 'Bureau', 'icon': 'bi-pencil', 'description': 'Fournitures de bureau'},
        {'name': 'Cosmétique', 'icon': 'bi-droplet', 'description': 'Produits cosmétiques'},
        {'name': 'Textile', 'icon': 'bi-bag', 'description': 'Vêtements et textiles'},
        {'name': 'Pharmacie', 'icon': 'bi-capsule', 'description': 'Produits pharmaceutiques'},
    ]
    
    categories = {}
    for data in categories_data:
        cat, created = Category.objects.get_or_create(
            name=data['name'],
            defaults={
                'slug': slugify(data['name']),
                'icon': data['icon'],
                'description': data['description']
            }
        )
        if not created and not cat.slug:
            cat.slug = slugify(data['name'])
            cat.save()
        categories[data['name']] = cat
        print(f"   ✓ Catégorie : {cat.name}")
    
    # Sous-catégories
    sub_data = [
        {'name': 'Riz & Pâtes', 'parent': 'Alimentation', 'icon': 'bi-egg-fried'},
        {'name': 'Jus & Sodas', 'parent': 'Boissons', 'icon': 'bi-cup-straw'},
        {'name': 'Téléphones', 'parent': 'Électronique', 'icon': 'bi-phone'},
        {'name': 'Peinture', 'parent': 'Quincaillerie', 'icon': 'bi-paint-bucket'},
        {'name': 'Papeterie', 'parent': 'Bureau', 'icon': 'bi-pen'},
        {'name': 'Soins visage', 'parent': 'Cosmétique', 'icon': 'bi-stars'},
        {'name': 'Hommes', 'parent': 'Textile', 'icon': 'bi-gender-male'},
        {'name': 'Médicaments', 'parent': 'Pharmacie', 'icon': 'bi-capsule-pill'},
    ]
    
    for data in sub_data:
        cat, created = Category.objects.get_or_create(
            name=data['name'],
            defaults={
                'slug': slugify(data['name']),
                'parent': categories[data['parent']],
                'icon': data['icon']
            }
        )
        if not created and not cat.slug:
            cat.slug = slugify(data['name'])
            cat.save()
        print(f"   ✓ Sous-catégorie : {cat.name}")
    
    print(f"✅ Catégories créées.\n")
    return categories


def create_brands():
    """Créer les marques."""
    from django.utils.text import slugify
    
    brands_data = [
        {'name': 'Samsung', 'website': 'https://samsung.com'},
        {'name': 'Nestlé', 'website': 'https://nestle.com'},
        {'name': 'Coca-Cola', 'website': 'https://coca-cola.com'},
        {'name': 'Unilever', 'website': 'https://unilever.com'},
        {'name': 'Lafarge', 'website': 'https://lafarge.com'},
        {'name': 'Bic', 'website': 'https://bic.com'},
        {'name': 'L\'Oréal', 'website': 'https://loreal.com'},
        {'name': 'Sanofi', 'website': 'https://sanofi.com'},
        {'name': 'Générique', 'website': ''},
    ]
    
    brands = {}
    for data in brands_data:
        brand, created = Brand.objects.get_or_create(
            name=data['name'],
            defaults={
                'slug': slugify(data['name']),
                'website': data['website']
            }
        )
        if not created and not brand.slug:
            brand.slug = slugify(data['name'])
            brand.save()
        brands[data['name']] = brand
        print(f"   ✓ Marque : {brand.name}")
    
    print(f"✅ {len(brands)} marques créées.\n")
    return brands


def create_units():
    """Créer les unités de mesure."""
    units_data = [
        {'name': 'Pièce', 'symbol': 'pc', 'type': 'PIECE'},
        {'name': 'Kilogramme', 'symbol': 'kg', 'type': 'WEIGHT'},
        {'name': 'Litre', 'symbol': 'L', 'type': 'VOLUME'},
        {'name': 'Mètre', 'symbol': 'm', 'type': 'LENGTH'},
        {'name': 'Carton', 'symbol': 'ctn', 'type': 'PACK'},
        {'name': 'Boîte', 'symbol': 'bte', 'type': 'PACK'},
        {'name': 'Sachet', 'symbol': 'sch', 'type': 'PACK'},
        {'name': 'Plaquette', 'symbol': 'plq', 'type': 'PACK'},
        {'name': 'Paquet', 'symbol': 'pqt', 'type': 'PACK'},
    ]
    
    units = {}
    for data in units_data:
        unit, created = Unit.objects.get_or_create(
            name=data['name'],
            defaults=data
        )
        units[data['name']] = unit
        print(f"   ✓ Unité : {unit.name} ({unit.symbol})")
    
    print(f"✅ {len(units)} unités créées.\n")
    return units


def create_products(categories, brands, units, users):
    """Créer les produits."""
    products_data = [
        # Alimentation
        {'name': 'Riz parfumé 25kg', 'category': 'Riz & Pâtes', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 12000, 'sell': 15000, 'min': 10, 'stock': 50},
        {'name': 'Spaghetti 500g', 'category': 'Riz & Pâtes', 'brand': 'Nestlé', 'unit': 'Paquet', 'cost': 350, 'sell': 500, 'min': 20, 'stock': 100},
        {'name': 'Lait en poudre 1kg', 'category': 'Alimentation', 'brand': 'Nestlé', 'unit': 'Boîte', 'cost': 2500, 'sell': 3500, 'min': 5, 'stock': 30},
        {'name': 'Sucre en poudre 1kg', 'category': 'Alimentation', 'brand': 'Générique', 'unit': 'Sachet', 'cost': 500, 'sell': 750, 'min': 20, 'stock': 80},
        {'name': 'Huile végétale 1L', 'category': 'Alimentation', 'brand': 'Unilever', 'unit': 'Litre', 'cost': 800, 'sell': 1200, 'min': 15, 'stock': 60},
        
        # Boissons
        {'name': 'Coca-Cola 1.5L', 'category': 'Jus & Sodas', 'brand': 'Coca-Cola', 'unit': 'Pièce', 'cost': 400, 'sell': 650, 'min': 24, 'stock': 120},
        {'name': 'Jus d\'orange 1L', 'category': 'Jus & Sodas', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 500, 'sell': 800, 'min': 10, 'stock': 45},
        {'name': 'Eau minérale 1.5L', 'category': 'Jus & Sodas', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 150, 'sell': 300, 'min': 50, 'stock': 200},
        
        # Électronique
        {'name': 'Téléphone Samsung A15', 'category': 'Téléphones', 'brand': 'Samsung', 'unit': 'Pièce', 'cost': 85000, 'sell': 110000, 'min': 2, 'stock': 10},
        {'name': 'Chargeur USB-C', 'category': 'Électronique', 'brand': 'Samsung', 'unit': 'Pièce', 'cost': 2500, 'sell': 4000, 'min': 10, 'stock': 25},
        {'name': 'Écouteurs Bluetooth', 'category': 'Électronique', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 3500, 'sell': 5500, 'min': 5, 'stock': 15},
        
        # Quincaillerie
        {'name': 'Ciment 50kg', 'category': 'Quincaillerie', 'brand': 'Lafarge', 'unit': 'Pièce', 'cost': 4500, 'sell': 6500, 'min': 10, 'stock': 40},
        {'name': 'Peinture blanche 5L', 'category': 'Peinture', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 8000, 'sell': 12000, 'min': 5, 'stock': 20},
        {'name': 'Clous 1kg', 'category': 'Quincaillerie', 'brand': 'Générique', 'unit': 'Sachet', 'cost': 500, 'sell': 800, 'min': 10, 'stock': 50},
        
        # Bureau
        {'name': 'Stylo Bic bleu', 'category': 'Papeterie', 'brand': 'Bic', 'unit': 'Pièce', 'cost': 50, 'sell': 100, 'min': 50, 'stock': 500},
        {'name': 'Cahier 200 pages', 'category': 'Papeterie', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 400, 'sell': 700, 'min': 20, 'stock': 100},
        {'name': 'Rame papier A4', 'category': 'Bureau', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 2500, 'sell': 4000, 'min': 10, 'stock': 35},
        
        # Cosmétique
        {'name': 'Crème visage 50ml', 'category': 'Soins visage', 'brand': 'L\'Oréal', 'unit': 'Pièce', 'cost': 3000, 'sell': 5000, 'min': 5, 'stock': 25},
        {'name': 'Savon liquide 500ml', 'category': 'Cosmétique', 'brand': 'Unilever', 'unit': 'Pièce', 'cost': 600, 'sell': 1000, 'min': 15, 'stock': 40},
        
        # Pharmacie
        {'name': 'Paracétamol 500mg', 'category': 'Médicaments', 'brand': 'Sanofi', 'unit': 'Plaquette', 'cost': 200, 'sell': 400, 'min': 20, 'stock': 100},
        {'name': 'Sirop toux 125ml', 'category': 'Médicaments', 'brand': 'Sanofi', 'unit': 'Pièce', 'cost': 1200, 'sell': 2000, 'min': 10, 'stock': 30},
        
        # Textile
        {'name': 'T-shirt coton', 'category': 'Hommes', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 2000, 'sell': 3500, 'min': 10, 'stock': 60},
        {'name': 'Pantalon jean', 'category': 'Hommes', 'brand': 'Générique', 'unit': 'Pièce', 'cost': 5000, 'sell': 8500, 'min': 5, 'stock': 25},
    ]
    
    products = []
    admin_user = users.get('ADMIN')
    
    # Ajouter l'unité Paquet si pas dans la liste
    # if 'Paquet' not in units:
    #     units['Paquet'], _ = Unit.objects.get_or_create(name='Paquet', defaults={'symbol': 'pqt', 'type': 'PACK'})
    
    for data in products_data:
        cat = categories.get(data['category'], list(categories.values())[0])
        brand = brands.get(data['brand'], list(brands.values())[0])
        unit = units.get(data['unit'], list(units.values())[0])
        
        product, created = Product.objects.get_or_create(
            name=data['name'],
            defaults={
                'category': cat,
                'brand': brand,
                'unit': unit,
                'cost_price': data['cost'],
                'selling_price': data['sell'],
                'min_stock': data['min'],
                'max_stock': data['stock'] * 2,
                'current_stock': data['stock'],
                'status': 'ACTIVE',
                'created_by': admin_user,
            }
        )
        products.append(product)
        print(f"   ✓ {product.name} - {product.selling_price} FCFA")
    
    print(f"✅ {len(products)} produits créés.\n")
    return products


def create_warehouses(users):
    """Créer les entrepôts."""
    warehouses_data = [
        {'name': 'Entrepôt Principal', 'code': 'EP01', 'city': 'Bamako', 'is_default': True},
        {'name': 'Magasin Annexe', 'code': 'MA01', 'city': 'Bamako', 'is_default': False},
        {'name': 'Dépôt Extérieur', 'code': 'DE01', 'city': 'Kati', 'is_default': False},
    ]
    
    warehouses = []
    admin_user = users.get('ADMIN')
    
    for data in warehouses_data:
        wh, created = Warehouse.objects.get_or_create(
            code=data['code'],
            defaults={
                'name': data['name'],
                'city': data['city'],
                'is_default': data['is_default'],
                'created_by': admin_user,
            }
        )
        warehouses.append(wh)
        print(f"   ✓ Entrepôt : {wh.name}")
    
    print(f"✅ {len(warehouses)} entrepôts créés.\n")
    return warehouses


def create_stock_items(products, warehouses, users):
    """Créer le stock initial."""
    admin_user = users.get('ADMIN')
    main_wh = warehouses[0]
    
    for product in products:
        if product.current_stock > 0:
            stock_item, created = StockItem.objects.get_or_create(
                product=product,
                warehouse=main_wh,
                defaults={
                    'quantity': product.current_stock,
                    'min_quantity': product.min_stock,
                    'max_quantity': product.max_stock,
                    'location': f'Rayon {random.randint(1,10)}',
                    'created_by': admin_user,
                }
            )
            
            # Créer mouvement initial
            if created:
                StockMovement.objects.create(
                    product=product,
                    warehouse=main_wh,
                    movement_type='IN',
                    quantity=product.current_stock,
                    unit_price=product.cost_price,
                    reference='STOCK INITIAL',
                    description=f'Stock initial {product.name}',
                    created_by=admin_user,
                )
    
    print(f"✅ Stock initial créé pour {len(products)} produits.\n")


def create_suppliers(users):
    """Créer les fournisseurs."""
    suppliers_data = [
        {'company_name': 'DistribAlim SARL', 'contact_name': 'Moussa Koné', 'phone': '+223 70 10 10 01', 'email': 'contact@distribalim.com', 'city': 'Bamako'},
        {'company_name': 'TechImport Mali', 'contact_name': 'Seydou Diarra', 'phone': '+223 70 10 10 02', 'email': 'info@techimport.ml', 'city': 'Bamako'},
        {'company_name': 'QuincaPro SARL', 'contact_name': 'Bakary Samaké', 'phone': '+223 70 10 10 03', 'email': 'ventes@quincapro.com', 'city': 'Kayes'},
        {'company_name': 'PharmaDistri', 'contact_name': 'Dr. Diallo', 'phone': '+223 70 10 10 04', 'email': 'commandes@pharmadistri.com', 'city': 'Bamako'},
        {'company_name': 'CosmétoMali', 'contact_name': 'Aïssata Maïga', 'phone': '+223 70 10 10 05', 'email': 'info@cosmetomali.com', 'city': 'Sikasso'},
    ]
    
    suppliers = []
    admin_user = users.get('ADMIN')
    
    for data in suppliers_data:
        supplier, created = Supplier.objects.get_or_create(
            company_name=data['company_name'],
            defaults={
                'contact_name': data['contact_name'],
                'phone': data['phone'],
                'email': data['email'],
                'city': data['city'],
                'country': 'Mali',
                'created_by': admin_user,
            }
        )
        suppliers.append(supplier)
        print(f"   ✓ Fournisseur : {supplier.company_name}")
    
    print(f"✅ {len(suppliers)} fournisseurs créés.\n")
    return suppliers


def create_customers(users):
    """Créer les clients."""
    customers_data = [
        {'first_name': 'Karim', 'last_name': 'Traoré', 'phone': '+223 70 20 20 01', 'customer_type': 'INDIVIDUAL'},
        {'first_name': 'Awa', 'last_name': 'Coulibaly', 'phone': '+223 70 20 20 02', 'customer_type': 'INDIVIDUAL'},
        {'company_name': 'Restaurant Le Bamakois', 'phone': '+223 70 20 20 03', 'customer_type': 'COMPANY'},
        {'company_name': 'Hôtel Salam', 'phone': '+223 70 20 20 04', 'customer_type': 'COMPANY'},
        {'first_name': 'Oumar', 'last_name': 'Sidibé', 'phone': '+223 70 20 20 05', 'customer_type': 'INDIVIDUAL'},
        {'company_name': 'Boutique Chez Awa', 'phone': '+223 70 20 20 06', 'customer_type': 'COMPANY'},
        {'first_name': 'Salif', 'last_name': 'Keita', 'phone': '+223 70 20 20 07', 'customer_type': 'INDIVIDUAL'},
        {'first_name': 'Bintou', 'last_name': 'Dembélé', 'phone': '+223 70 20 20 08', 'customer_type': 'INDIVIDUAL'},
        {'company_name': 'Pharmacie du Marché', 'phone': '+223 70 20 20 09', 'customer_type': 'COMPANY'},
        {'first_name': 'Client Divers', 'last_name': '', 'phone': '', 'customer_type': 'INDIVIDUAL'},
    ]
    
    customers = []
    admin_user = users.get('ADMIN')
    
    for data in customers_data:
        customer, created = Customer.objects.get_or_create(
            phone=data['phone'] if data['phone'] else None,
            defaults={
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'company_name': data.get('company_name', ''),
                'customer_type': data['customer_type'],
                'city': 'Bamako',
                'country': 'Mali',
                'created_by': admin_user,
            }
        )
        if created and not data['phone']:
            customer.phone = None
            customer.save()
        customers.append(customer)
        print(f"   ✓ Client : {customer.full_name}")
    
    print(f"✅ {len(customers)} clients créés.\n")
    return customers


def create_purchases(products, suppliers, warehouses, users):
    """Créer des commandes d'achat."""
    admin_user = users.get('ADMIN')
    main_wh = warehouses[0]
    
    today = date.today()
    
    for i in range(5):
        supplier = random.choice(suppliers)
        order = PurchaseOrder.objects.create(
            supplier=supplier,
            warehouse=main_wh,
            status=random.choice(['RECEIVED', 'PAID', 'COMPLETED']),
            order_date=today - timedelta(days=random.randint(5, 60)),
            expected_date=today - timedelta(days=random.randint(1, 30)),
            notes=f'Commande test #{i+1}',
            created_by=admin_user,
        )
        
        # Ajouter 2 à 4 produits
        total = 0
        for _ in range(random.randint(2, 4)):
            product = random.choice(products)
            qty = random.randint(10, 50)
            price = product.cost_price * Decimal(random.uniform(0.9, 1.0))
            
            item = PurchaseItem.objects.create(
                purchase_order=order,
                product=product,
                quantity=qty,
                received_quantity=qty,
                unit_price=round(price, 2),
                created_by=admin_user,
            )
            total += item.total_price
        
        # Ajouter un paiement partiel ou total
        payment_amount = total * Decimal(random.uniform(0.5, 1.0))
        PurchasePayment.objects.create(
            purchase_order=order,
            amount=round(payment_amount, 2),
            payment_date=today - timedelta(days=random.randint(1, 30)),
            payment_method=random.choice(['CASH', 'BANK', 'MOBILE']),
            reference=f'PAY-{order.order_number}',
            created_by=admin_user,
        )
        
        print(f"   ✓ Commande {order.order_number} - {supplier.company_name} - {round(total, 2)} FCFA")
    
    print(f"✅ 5 commandes d'achat créées.\n")


def create_sales(products, customers, warehouses, users):
    """Créer des ventes."""
    admin_user = users.get('ADMIN')
    cashier_user = users.get('CASHIER')
    main_wh = warehouses[0]
    
    today = date.today()
    
    for i in range(15):
        customer = random.choice(customers)
        sale = Sale.objects.create(
            customer=customer,
            warehouse=main_wh,
            sale_type=random.choice(['COUNTER', 'ORDER']),
            status=random.choice(['CONFIRMED', 'PAID', 'COMPLETED']),
            sale_date=today - timedelta(days=random.randint(0, 30), hours=random.randint(8, 18)),
            created_by=random.choice([admin_user, cashier_user]),
        )
        
        # Ajouter 1 à 5 produits
        total = 0
        for _ in range(random.randint(1, 5)):
            product = random.choice(products)
            qty = random.randint(1, 5)
            price = product.selling_price
            
            item = SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=qty,
                unit_price=price,
                created_by=sale.created_by,
            )
            total += item.total_price
        
        # Appliquer une remise parfois
        if random.random() > 0.7:
            sale.discount_percent = Decimal(random.randint(5, 15))
            sale.discount = total * (sale.discount_percent / 100)
        
        sale.total_amount = total - sale.discount
        sale.save()
        
        # Paiement
        if sale.status in ['PAID', 'COMPLETED']:
            SalePayment.objects.create(
                sale=sale,
                amount=sale.total_amount,
                payment_method=random.choice(['CASH', 'MOBILE']),
                created_by=sale.created_by,
            )
        
        print(f"   ✓ Vente {sale.sale_number} - {customer.full_name} - {round(sale.total_amount, 2)} FCFA")
    
    print(f"✅ 15 ventes créées.\n")


def create_invoices(customers, users):
    """Créer des factures."""
    admin_user = users.get('ADMIN')
    today = date.today()
    
    for i in range(5):
        customer = random.choice(customers)
        invoice = Invoice.objects.create(
            customer=customer,
            invoice_type='INVOICE',
            status=random.choice(['ISSUED', 'PAID']),
            invoice_date=today - timedelta(days=random.randint(5, 60)),
            due_date=today + timedelta(days=30),
            tax_rate=18,
            notes=f'Facture test #{i+1}',
            created_by=admin_user,
        )
        
        # Ajouter des articles
        total = 0
        for _ in range(random.randint(1, 3)):
            desc = random.choice(['Consultation', 'Service technique', 'Maintenance', 'Livraison', 'Installation'])
            qty = random.randint(1, 3)
            price = Decimal(random.randint(5000, 50000))
            
            item = InvoiceItem.objects.create(
                invoice=invoice,
                description=desc,
                quantity=qty,
                unit_price=price,
                created_by=admin_user,
            )
            total += item.total_price
        
        invoice.total_amount = total
        invoice.remaining_amount = total
        invoice.save()
        
        print(f"   ✓ Facture {invoice.invoice_number} - {customer.full_name} - {round(total, 2)} FCFA")
    
    print(f"✅ 5 factures créées.\n")


def create_accounting(users):
    """Créer les données comptables."""
    admin_user = users.get('ADMIN')
    
    # Créer la caisse
    cash_register, created = CashRegister.objects.get_or_create(
        name='Caisse principale',
        defaults={'balance': 500000, 'created_by': admin_user}
    )
    
    # Mouvements de caisse
    movements = [
        {'type': 'IN', 'amount': 500000, 'desc': 'Fonds de caisse initial'},
        {'type': 'IN', 'amount': 150000, 'desc': 'Encaissement vente comptoir'},
        {'type': 'OUT', 'amount': 50000, 'desc': 'Achat fournitures bureau'},
        {'type': 'IN', 'amount': 200000, 'desc': 'Encaissement client'},
        {'type': 'OUT', 'amount': 100000, 'desc': 'Paiement fournisseur'},
    ]
    
    for mov in movements:
        CashMovement.objects.create(
            cash_register=cash_register,
            movement_type=mov['type'],
            amount=mov['amount'],
            description=mov['desc'],
            created_by=admin_user,
        )
    
    # Journaux
    journals_data = [
        {'code': 'ACH', 'name': 'Achats'},
        {'code': 'VTE', 'name': 'Ventes'},
        {'code': 'BQ', 'name': 'Banque'},
        {'code': 'CS', 'name': 'Caisse'},
        {'code': 'OD', 'name': 'Opérations diverses'},
    ]
    
    journals = {}
    for data in journals_data:
        journal, created = Journal.objects.get_or_create(code=data['code'], defaults=data)
        journals[data['code']] = journal
    
    # Comptes
    accounts_data = [
        {'code': '701', 'name': 'Ventes', 'type': 'INCOME'},
        {'code': '601', 'name': 'Achats', 'type': 'EXPENSE'},
        {'code': '401', 'name': 'Fournisseurs', 'type': 'LIABILITY'},
        {'code': '411', 'name': 'Clients', 'type': 'ASSET'},
        {'code': '521', 'name': 'Banque', 'type': 'ASSET'},
        {'code': '531', 'name': 'Caisse', 'type': 'ASSET'},
    ]
    
    accounts = {}
    for data in accounts_data:
        account, created = Account.objects.get_or_create(code=data['code'], defaults=data)
        accounts[data['code']] = account
    
    print(f"✅ Données comptables créées.\n")


def main():
    """Fonction principale."""
    print("=" * 60)
    print("  📥 INITIALISATION DES DONNÉES STOCKPRO")
    print("=" * 60)
    print()
    
    # Demander confirmation
    response = input("⚠️  Ce script va supprimer toutes les données existantes. Continuer ? (o/n) : ")
    if response.lower() != 'o':
        print("❌ Annulé.")
        return
    
    print()
    clear_data()
    
    company = create_company()
    users = create_users(company)
    categories = create_categories()
    brands = create_brands()
    units = create_units()
    products = create_products(categories, brands, units, users)
    warehouses = create_warehouses(users)
    create_stock_items(products, warehouses, users)
    suppliers = create_suppliers(users)
    customers = create_customers(users)
    create_purchases(products, suppliers, warehouses, users)
    create_sales(products, customers, warehouses, users)
    create_invoices(customers, users)
    create_accounting(users)
    
    print("=" * 60)
    print("  ✅ INITIALISATION TERMINÉE AVEC SUCCÈS !")
    print("=" * 60)
    print()
    print("📋 RÉSUMÉ :")
    print(f"   • 1 entreprise")
    print(f"   • 7 utilisateurs (admin, gestionnaire, caissier, magasinier, comptable, commercial, auditeur)")
    print(f"   • 8 catégories + 8 sous-catégories")
    print(f"   • 9 marques")
    print(f"   • 8 unités")
    print(f"   • 22 produits")
    print(f"   • 3 entrepôts")
    print(f"   • 5 fournisseurs")
    print(f"   • 10 clients")
    print(f"   • 5 commandes d'achat")
    print(f"   • 15 ventes")
    print(f"   • 5 factures")
    print()
    print("🔑 IDENTIFIANTS DE CONNEXION :")
    print("   admin / Admin2024!")
    print("   gestionnaire / Gestion2024!")
    print("   caissier / Caisse2024!")
    print("   magasinier / Magasin2024!")
    print("   comptable / Compta2024!")
    print("   commercial / Commerc2024!")
    print("   auditeur / Audit2024!")
    print()


if __name__ == '__main__':
    main()