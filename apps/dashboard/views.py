from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count
from django.db import models
from datetime import date, timedelta
import os
from django.conf import settings
from django.http import FileResponse
from django.core.management import call_command


@login_required
def index(request):
    """Dashboard principal - Redirige vers le dashboard spécifique au rôle"""
    user = request.user
    role = user.role
    today = date.today()
    month_start = today.replace(day=1)

    context = {
        'title': 'Tableau de bord',
        'current_time': timezone.now(),
        'user_role': role,
        'user_role_display': user.get_role_display(),
    }

    # Mapping rôle -> template
    role_templates = {
        'ADMIN': 'dashboard/admin_dashboard.html',
        'MANAGER': 'dashboard/manager_dashboard.html',
        'CASHIER': 'dashboard/cashier_dashboard.html',
        'STOREKEEPER': 'dashboard/storekeeper_dashboard.html',
        'ACCOUNTANT': 'dashboard/accountant_dashboard.html',
        'SALESPERSON': 'dashboard/salesperson_dashboard.html',
        'AUDITOR': 'dashboard/auditor_dashboard.html',
        'HR': 'dashboard/hr_dashboard.html',
    }

    template = role_templates.get(role, 'dashboard/index.html')

    # Charger les données selon le rôle
    if role == 'ADMIN':
        context.update(_dashboard_admin(request, today, month_start))
    elif role == 'MANAGER':
        context.update(_dashboard_manager(request, today, month_start))
    elif role == 'CASHIER':
        context.update(_dashboard_cashier(request, today, month_start))
    elif role == 'STOREKEEPER':
        context.update(_dashboard_storekeeper(request, today, month_start))
    elif role == 'ACCOUNTANT':
        context.update(_dashboard_accountant(request, today, month_start))
    elif role == 'SALESPERSON':
        context.update(_dashboard_salesperson(request, today, month_start))
    elif role == 'AUDITOR':
        context.update(_dashboard_auditor(request, today, month_start))
    elif role == 'HR':
        context.update(_dashboard_hr(request, today, month_start))

    return render(request, template, context)


# ============================================
# DASHBOARD ADMINISTRATEUR
# ============================================
def _dashboard_admin(request, today, month_start):
    from apps.sales.models import Sale, SaleItem
    from apps.purchases.models import PurchaseOrder
    from apps.products.models import Product
    from apps.inventory.models import StockItem, StockMovement
    from apps.customers.models import Customer
    from apps.suppliers.models import Supplier
    from apps.accounting.models import CashRegister

    # Ventes
    sales_today = Sale.objects.filter(
        sale_date__date=today, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))
    
    sales_month = Sale.objects.filter(
        sale_date__date__gte=month_start, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    # Achats
    purchases_month = PurchaseOrder.objects.filter(
        created_at__date__gte=month_start, status__in=['RECEIVED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    # Stock
    total_products = Product.objects.filter(status='ACTIVE').count()
    stock_value = sum(
        item.quantity * item.product.cost_price
        for item in StockItem.objects.filter(quantity__gt=0).select_related('product')
    )
    low_stock = StockItem.objects.filter(
        quantity__lte=models.F('min_quantity'), quantity__gt=0
    ).count()
    out_stock = StockItem.objects.filter(quantity=0).count()

    # Clients & Fournisseurs
    new_customers = Customer.objects.filter(created_at__date__gte=month_start).count()
    active_suppliers = Supplier.objects.filter(is_active=True).count()

    # Trésorerie
    total_cash = sum(cr.balance for cr in CashRegister.objects.filter(is_active=True))

    # Bénéfice
    profit = (sales_month['total'] or 0) - (purchases_month['total'] or 0)

    # Listes récentes
    last_sales = Sale.objects.select_related('customer').order_by('-sale_date')[:5]
    last_purchases = PurchaseOrder.objects.select_related('supplier').order_by('-created_at')[:5]
    last_movements = StockMovement.objects.select_related('product', 'warehouse').order_by('-created_at')[:5]

    # Top produits
    top_products = SaleItem.objects.filter(
        sale__status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).values('product__name').annotate(
        total_qty=Sum('quantity'), total_amount=Sum('total_price')
    ).order_by('-total_qty')[:5]

    # Graphique 7 jours
    sales_chart_labels = []
    sales_chart_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_sales = Sale.objects.filter(
            sale_date__date=day, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        sales_chart_labels.append(day.strftime('%d/%m'))
        sales_chart_data.append(float(day_sales))

    # Alertes
    alerts = []
    if out_stock > 0:
        alerts.append({'type': 'danger', 'message': f'{out_stock} produit(s) en rupture de stock'})
    if low_stock > 0:
        alerts.append({'type': 'warning', 'message': f'{low_stock} produit(s) en stock faible'})

    return {
        'sales_today': sales_today['total'] or 0,
        'sales_today_count': sales_today['count'],
        'sales_month': sales_month['total'] or 0,
        'sales_month_count': sales_month['count'],
        'purchases_month': purchases_month['total'] or 0,
        'purchases_month_count': purchases_month['count'],
        'total_products': total_products,
        'stock_value': stock_value,
        'low_stock': low_stock,
        'out_stock': out_stock,
        'new_customers': new_customers,
        'active_suppliers': active_suppliers,
        'total_cash': total_cash,
        'profit': profit,
        'last_sales': last_sales,
        'last_purchases': last_purchases,
        'last_movements': last_movements,
        'top_products': top_products,
        'sales_chart_labels': sales_chart_labels,
        'sales_chart_data': sales_chart_data,
        'alerts': alerts,
    }


# ============================================
# DASHBOARD MANAGER
# ============================================
def _dashboard_manager(request, today, month_start):
    from apps.sales.models import Sale
    from apps.purchases.models import PurchaseOrder
    from apps.inventory.models import StockItem
    from apps.customers.models import Customer

    sales_today = Sale.objects.filter(
        sale_date__date=today, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))
    
    sales_month = Sale.objects.filter(
        sale_date__date__gte=month_start, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    purchases_month = PurchaseOrder.objects.filter(
        created_at__date__gte=month_start, status__in=['RECEIVED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'))

    low_stock = StockItem.objects.filter(
        quantity__lte=models.F('min_quantity'), quantity__gt=0
    ).count()
    out_stock = StockItem.objects.filter(quantity=0).count()
    new_customers = Customer.objects.filter(created_at__date__gte=month_start).count()
    profit = (sales_month['total'] or 0) - (purchases_month['total'] or 0)

    last_sales = Sale.objects.select_related('customer').order_by('-sale_date')[:5]
    last_purchases = PurchaseOrder.objects.select_related('supplier').order_by('-created_at')[:5]

    # Top produits
    from apps.sales.models import SaleItem
    top_products = SaleItem.objects.filter(
        sale__status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).values('product__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('-total_qty')[:5]

    # Graphique 7 jours
    sales_chart_labels = []
    sales_chart_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_sales = Sale.objects.filter(
            sale_date__date=day, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        sales_chart_labels.append(day.strftime('%d/%m'))
        sales_chart_data.append(float(day_sales))

    alerts = []
    if out_stock > 0:
        alerts.append({'type': 'danger', 'message': f'{out_stock} produit(s) en rupture'})
    if low_stock > 0:
        alerts.append({'type': 'warning', 'message': f'{low_stock} produit(s) en stock faible'})

    return {
        'sales_today': sales_today['total'] or 0,
        'sales_today_count': sales_today['count'],
        'sales_month': sales_month['total'] or 0,
        'sales_month_count': sales_month['count'],
        'purchases_month': purchases_month['total'] or 0,
        'low_stock': low_stock,
        'out_stock': out_stock,
        'new_customers': new_customers,
        'profit': profit,
        'last_sales': last_sales,
        'last_purchases': last_purchases,
        'top_products': top_products,
        'sales_chart_labels': sales_chart_labels,
        'sales_chart_data': sales_chart_data,
        'alerts': alerts,
    }


# ============================================
# DASHBOARD CAISSIER
# ============================================
def _dashboard_cashier(request, today, month_start):
    from apps.sales.models import Sale

    my_sales_today = Sale.objects.filter(
        created_by=request.user, sale_date__date=today
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    my_sales_month = Sale.objects.filter(
        created_by=request.user, sale_date__date__gte=month_start
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    all_sales_today = Sale.objects.filter(
        sale_date__date=today, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    last_sales = Sale.objects.select_related('customer').filter(
        created_by=request.user
    ).order_by('-sale_date')[:10]

    from apps.sales.models import SaleItem
    popular = SaleItem.objects.filter(
        sale__sale_date__date=today
    ).values('product__name').annotate(total=Sum('quantity')).order_by('-total')[:5]

    return {
        'my_sales_today': my_sales_today['total'] or 0,
        'my_sales_today_count': my_sales_today['count'],
        'my_sales_month': my_sales_month['total'] or 0,
        'my_sales_month_count': my_sales_month['count'],
        'all_sales_today': all_sales_today['total'] or 0,
        'all_sales_today_count': all_sales_today['count'],
        'last_sales': last_sales,
        'popular_products': popular,
    }


# ============================================
# DASHBOARD MAGASINIER
# ============================================
def _dashboard_storekeeper(request, today, month_start):
    from apps.inventory.models import StockItem, StockMovement
    from apps.products.models import Product

    total_products = Product.objects.filter(status='ACTIVE').count()
    stock_value = sum(
        item.quantity * item.product.cost_price
        for item in StockItem.objects.filter(quantity__gt=0).select_related('product')
    )
    low_stock = StockItem.objects.filter(
        quantity__lte=models.F('min_quantity'), quantity__gt=0
    ).count()
    out_stock = StockItem.objects.filter(quantity=0).count()

    last_movements = StockMovement.objects.select_related('product', 'warehouse').order_by('-created_at')[:15]
    to_reorder = StockItem.objects.filter(
        quantity__lte=models.F('min_quantity')
    ).select_related('product', 'warehouse')[:10]

    return {
        'total_products': total_products,
        'stock_value': stock_value,
        'low_stock': low_stock,
        'out_stock': out_stock,
        'last_movements': last_movements,
        'to_reorder': to_reorder,
    }


# ============================================
# DASHBOARD COMPTABLE
# ============================================
def _dashboard_accountant(request, today, month_start):
    from apps.sales.models import Sale
    from apps.purchases.models import PurchaseOrder
    from apps.invoices.models import Invoice
    from apps.accounting.models import CashRegister, BankAccount

    sales_month = Sale.objects.filter(
        sale_date__date__gte=month_start, status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'))
    
    purchases_month = PurchaseOrder.objects.filter(
        created_at__date__gte=month_start, status__in=['RECEIVED', 'PAID', 'COMPLETED']
    ).aggregate(total=Sum('total_amount'))

    profit = (sales_month['total'] or 0) - (purchases_month['total'] or 0)

    unpaid_invoices = Invoice.objects.filter(
        status__in=['ISSUED', 'PARTIALLY_PAID']
    ).select_related('customer')[:10]
    total_receivables = sum(inv.remaining_amount for inv in unpaid_invoices)

    unpaid_purchases = PurchaseOrder.objects.filter(
        status__in=['RECEIVED', 'PARTIALLY_PAID']
    ).select_related('supplier')[:10]
    total_payables = sum(po.remaining_amount for po in unpaid_purchases)

    total_cash = sum(cr.balance for cr in CashRegister.objects.filter(is_active=True))
    total_bank = sum(ba.balance for ba in BankAccount.objects.filter(is_active=True))

    return {
        'sales_month': sales_month['total'] or 0,
        'purchases_month': purchases_month['total'] or 0,
        'profit': profit,
        'unpaid_invoices': unpaid_invoices,
        'total_receivables': total_receivables,
        'unpaid_purchases': unpaid_purchases,
        'total_payables': total_payables,
        'total_cash': total_cash,
        'total_bank': total_bank,
    }


# ============================================
# DASHBOARD COMMERCIAL
# ============================================
def _dashboard_salesperson(request, today, month_start):
    from apps.sales.models import Sale
    from apps.customers.models import Customer
    from apps.crm.models import Opportunity, Activity

    my_sales_today = Sale.objects.filter(
        created_by=request.user, sale_date__date=today
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    my_sales_month = Sale.objects.filter(
        created_by=request.user, sale_date__date__gte=month_start
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    new_customers = Customer.objects.filter(
        created_by=request.user, created_at__date__gte=month_start
    ).count()

    my_opportunities = Opportunity.objects.filter(
        assigned_to=request.user,
        stage__in=['PROSPECTING', 'QUALIFICATION', 'PROPOSAL', 'NEGOTIATION']
    )[:10]
    pipeline_value = sum(o.amount for o in my_opportunities)

    my_activities = Activity.objects.filter(
        assigned_to=request.user, status='PLANNED'
    ).order_by('due_date')[:5]

    return {
        'my_sales_today': my_sales_today['total'] or 0,
        'my_sales_today_count': my_sales_today['count'],
        'my_sales_month': my_sales_month['total'] or 0,
        'my_sales_month_count': my_sales_month['count'],
        'new_customers': new_customers,
        'my_opportunities': my_opportunities,
        'pipeline_value': pipeline_value,
        'my_activities': my_activities,
    }


# ============================================
# DASHBOARD AUDITEUR
# ============================================
def _dashboard_auditor(request, today, month_start):
    from apps.sales.models import Sale
    from apps.purchases.models import PurchaseOrder
    from apps.inventory.models import StockItem
    from apps.audit_logs.models import AuditLog

    sales_month = Sale.objects.filter(
        sale_date__date__gte=month_start
    ).aggregate(total=Sum('total_amount'), count=Count('id'))

    purchases_month = PurchaseOrder.objects.filter(
        created_at__date__gte=month_start
    ).aggregate(total=Sum('total_amount'))

    stock_value = sum(
        item.quantity * item.product.cost_price
        for item in StockItem.objects.filter(quantity__gt=0).select_related('product')
    )

    recent_logs = AuditLog.objects.select_related('user').order_by('-created_at')[:20]

    return {
        'sales_month': sales_month['total'] or 0,
        'sales_month_count': sales_month['count'],
        'purchases_month': purchases_month['total'] or 0,
        'stock_value': stock_value,
        'recent_logs': recent_logs,
    }


# ============================================
# DASHBOARD RH
# ============================================
def _dashboard_hr(request, today, month_start):
    from apps.hr.models import Employee, Leave, Attendance, PerformanceReview

    total_employees = Employee.objects.filter(status='ACTIVE').count()
    pending_leaves = Leave.objects.filter(status='PENDING').count()
    today_attendance = Attendance.objects.filter(date=today).count()
    reviews_this_month = PerformanceReview.objects.filter(
        review_date__month=today.month, review_date__year=today.year
    ).count()

    leaves_pending = Leave.objects.filter(
        status='PENDING'
    ).select_related('employee__user')[:5]

    birthdays = Employee.objects.filter(
        birth_date__month=today.month, status='ACTIVE'
    ).select_related('user')[:5]

    employees = Employee.objects.filter(
        status='ACTIVE'
    ).select_related('user')[:10]

    return {
        'total_employees': total_employees,
        'pending_leaves': pending_leaves,
        'today_attendance': today_attendance,
        'reviews_this_month': reviews_this_month,
        'leaves_pending': leaves_pending,
        'birthdays': birthdays,
        'employees': employees,
    }


# ============================================
# SAUVEGARDE
# ============================================
@login_required
def backup_database(request):
    if request.method == 'POST':
        try:
            backup_dir = os.path.join(settings.BASE_DIR, 'backups')
            os.makedirs(backup_dir, exist_ok=True)
            timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
            filename = f'stockpro_backup_{timestamp}.json'
            filepath = os.path.join(backup_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                call_command('dumpdata',
                    exclude=['contenttypes', 'sessions', 'admin.logentry',
                             'axes.accesslog', 'axes.accessattempt'],
                    stdout=f, indent=2)
            messages.success(request, f'Sauvegarde créée : {filename}')
            response = FileResponse(open(filepath, 'rb'), as_attachment=True, filename=filename)
            return response
        except Exception as e:
            messages.error(request, f'Erreur lors de la sauvegarde : {e}')
            return redirect('dashboard:backup')

    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    backups = []
    if os.path.exists(backup_dir):
        backups = sorted([f for f in os.listdir(backup_dir) if f.endswith('.json')], reverse=True)[:10]

    return render(request, 'dashboard/backup.html', {
        'title': 'Sauvegarde',
        'backups': backups,
    })


# ============================================
# RESTAURATION
# ============================================
@login_required
def restore_database(request):
    if request.method == 'POST' and 'backup_file' in request.FILES:
        try:
            import tempfile
            backup_file = request.FILES['backup_file']
            with tempfile.NamedTemporaryFile(mode='wb', suffix='.json', delete=False) as tmp:
                for chunk in backup_file.chunks():
                    tmp.write(chunk)
                tmp_path = tmp.name
            call_command('loaddata', tmp_path)
            os.unlink(tmp_path)
            messages.success(request, 'Base de données restaurée avec succès !')
            return redirect('dashboard:index')
        except Exception as e:
            messages.error(request, f'Erreur lors de la restauration : {e}')
            return redirect('dashboard:restore')

    return render(request, 'dashboard/restore.html', {
        'title': 'Restaurer',
    })