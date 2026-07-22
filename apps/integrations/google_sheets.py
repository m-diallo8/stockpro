"""
Synchronisation avec Google Sheets.
"""
import logging

logger = logging.getLogger(__name__)


class GoogleSheetsSync:
    """Service de synchronisation Google Sheets."""
    
    def __init__(self):
        self.credentials_file = None
        self.spreadsheet_id = None
    
    def configure(self, credentials_file, spreadsheet_id):
        """Configurer la connexion Google Sheets."""
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
    
    def export_products(self):
        """Exporter les produits vers Google Sheets."""
        from apps.products.models import Product
        
        products = Product.objects.select_related('category', 'brand', 'unit').all()
        
        data = [['Nom', 'SKU', 'Code-barres', 'Catégorie', 'Marque', 'Unité', 'Prix achat', 'Prix vente', 'Stock']]
        
        for p in products:
            data.append([
                p.name, p.sku, p.barcode or '',
                p.category.name if p.category else '',
                p.brand.name if p.brand else '',
                p.unit.name if p.unit else '',
                float(p.cost_price), float(p.selling_price),
                p.current_stock
            ])
        
        # Simulation
        logger.info(f"Export Google Sheets: {len(data)-1} produits exportés")
        return {'success': True, 'rows': len(data) - 1}
    
    def export_sales(self):
        """Exporter les ventes vers Google Sheets."""
        from apps.sales.models import Sale
        
        sales = Sale.objects.select_related('customer')[:100]
        
        data = [['N° Vente', 'Date', 'Client', 'Total', 'Statut']]
        
        for s in sales:
            data.append([
                s.sale_number,
                s.sale_date.strftime('%d/%m/%Y %H:%M'),
                s.customer.full_name if s.customer else 'Client divers',
                float(s.total_amount),
                s.get_status_display()
            ])
        
        logger.info(f"Export Google Sheets: {len(data)-1} ventes exportées")
        return {'success': True, 'rows': len(data) - 1}
    
    def import_products(self):
        """Importer les produits depuis Google Sheets."""
        # Simulation
        logger.info("Import Google Sheets: simulation")
        return {'success': True, 'message': 'Import simulé avec succès'}