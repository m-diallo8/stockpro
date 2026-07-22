"""
Views for accounts management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordChangeDoneView,
)

from .models import ModulePermission, User, UserProfile, Company
from .forms import (
    CustomAuthenticationForm,
    CustomUserChangeForm,
    UserProfileForm,
    CustomPasswordChangeForm,
    CustomUserCreationForm,
    AdminPasswordChangeForm,
)


from django.views.decorators.cache import never_cache
from django.utils.decorators import method_decorator

class CustomLoginView(LoginView):
    form_class = CustomAuthenticationForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    @method_decorator(never_cache)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            self.request.session.set_expiry(0)
        else:
            self.request.session.set_expiry(30 * 24 * 60 * 60)
        
        user = form.get_user()
        # Mise à jour asynchrone de la dernière IP (plus rapide)
        from django.db import transaction
        with transaction.atomic():
            user.last_login_ip = self.request.META.get('REMOTE_ADDR')
            user.save(update_fields=['last_login_ip', 'last_login'])
        
        messages.success(self.request, f'Bienvenue {user.get_full_name() or user.username} !')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Connexion'
        # Pas de requêtes lourdes ici
        return context


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')
    
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, _('Vous avez ete deconnecte avec succes.'))
        return super().dispatch(request, *args, **kwargs)


@login_required
def profile_view(request):
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    context = {
        'title': 'Mon Profil',
        'user': user,
        'profile': profile,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def profile_edit(request):
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        user_form = CustomUserChangeForm(request.POST, request.FILES, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, _('Profil mis a jour avec succes !'))
            return redirect('accounts:profile')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        user_form = CustomUserChangeForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'title': 'Modifier mon Profil',
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile_edit.html', context)


class CustomPasswordChangeView(PasswordChangeView):
    form_class = CustomPasswordChangeForm
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:password_change_done')
    
    def form_valid(self, form):
        messages.success(self.request, _('Mot de passe change avec succes !'))
        return super().form_valid(form)


class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'accounts/password_change_done.html'


# ============================================
# COMPANY SETTINGS
# ============================================

@login_required
def company_settings(request):
    if request.user.role not in ['ADMIN', 'MANAGER', 'AUDITOR']:
        messages.error(request, "Acces non autorise.")
        return redirect('dashboard:index')
    
    if request.user.role == 'AUDITOR' and request.method == 'POST':
        messages.error(request, "L'auditeur ne peut pas modifier les parametres.")
        return redirect('accounts:company_settings')
    
    company = Company.objects.first()
    if not company:
        company = Company.objects.create(name="Mon Entreprise")
    
    if request.method == 'POST':
        company.name = request.POST.get('name', company.name)
        company.legal_form = request.POST.get('legal_form', company.legal_form)
        company.registration_number = request.POST.get('registration_number', company.registration_number)
        company.tax_id = request.POST.get('tax_id', company.tax_id)
        company.email = request.POST.get('email', company.email)
        company.phone = request.POST.get('phone', company.phone)
        company.website = request.POST.get('website', company.website)
        company.address = request.POST.get('address', company.address)
        company.city = request.POST.get('city', company.city)
        company.country = request.POST.get('country', company.country)
        company.postal_code = request.POST.get('postal_code', company.postal_code)
        company.currency = request.POST.get('currency', company.currency)
        company.currency_symbol = request.POST.get('currency_symbol', company.currency_symbol)
        company.invoice_prefix = request.POST.get('invoice_prefix', company.invoice_prefix)
        company.invoice_footer_text = request.POST.get('invoice_footer_text', company.invoice_footer_text)
        company.invoice_legal_mentions = request.POST.get('invoice_legal_mentions', company.invoice_legal_mentions)
        
        if 'logo' in request.FILES:
            company.logo = request.FILES['logo']
        
        company.save()
        messages.success(request, 'Parametres de l\'entreprise mis a jour avec succes !')
        return redirect('accounts:company_settings')
    
    context = {
        'title': 'Parametres Entreprise',
        'company': company,
        'is_readonly': request.user.role == 'AUDITOR',
    }
    return render(request, 'accounts/company_settings.html', context)


# ============================================
# USER MANAGEMENT
# ============================================

@login_required
def user_list(request):
    if request.user.role not in ['ADMIN', 'MANAGER', 'AUDITOR']:
        messages.error(request, "Acces non autorise.")
        return redirect('dashboard:index')
    
    users = User.objects.all().order_by('-date_joined')
    
    context = {
        'title': 'Gestion des Utilisateurs',
        'users': users,
        'is_readonly': request.user.role == 'AUDITOR',
    }
    return render(request, 'accounts/user_list.html', context)


@login_required
def user_create(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Seul l'administrateur peut creer des utilisateurs.")
        return redirect('accounts:user_list')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.company = Company.objects.first()
            user.save()
            messages.success(request, f'Utilisateur {user.username} cree avec succes !')
            return redirect('accounts:user_list')
    else:
        form = CustomUserCreationForm()
    
    context = {
        'title': 'Nouvel Utilisateur',
        'form': form,
    }
    return render(request, 'accounts/user_form.html', context)


@login_required
def user_edit(request, pk):
    if request.user.role not in ['ADMIN', 'MANAGER']:
        messages.error(request, "Acces non autorise.")
        return redirect('accounts:user_list')
    
    user = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Utilisateur {user.username} modifie avec succes !')
            return redirect('accounts:user_list')
    else:
        form = CustomUserChangeForm(instance=user)
    
    context = {
        'title': f'Modifier : {user.get_full_name() or user.username}',
        'form': form,
        'edit_user': user,
    }
    return render(request, 'accounts/user_form.html', context)


@login_required
def user_toggle_active(request, pk):
    if request.user.role != 'ADMIN':
        messages.error(request, "Seul l'administrateur peut gerer les utilisateurs.")
        return redirect('accounts:user_list')
    
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save()
    
    status = "active" if user.is_active else "desactive"
    messages.success(request, f'Utilisateur {user.username} {status}.')
    return redirect('accounts:user_list')


@login_required
def admin_change_user_password(request, pk):
    if request.user.role != 'ADMIN':
        messages.error(request, "Seul l'administrateur peut changer les mots de passe.")
        return redirect('accounts:user_list')
    
    target_user = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        form = AdminPasswordChangeForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password1']
            target_user.set_password(new_password)
            target_user.last_password_change = timezone.now()
            target_user.save()
            messages.success(
                request,
                f'Mot de passe de {target_user.get_full_name() or target_user.username} change avec succes !'
            )
            return redirect('accounts:user_list')
        else:
            messages.error(request, 'Veuillez corriger les erreurs.')
    else:
        form = AdminPasswordChangeForm()
    
    context = {
        'title': f'Changer mot de passe : {target_user.get_full_name() or target_user.username}',
        'form': form,
        'target_user': target_user,
    }
    return render(request, 'accounts/admin_change_password.html', context)


@login_required
def user_permissions(request, pk):
    """Gérer les permissions d'un utilisateur (Admin only)."""
    if request.user.role != 'ADMIN':
        messages.error(request, "Seul l'administrateur peut gérer les permissions.")
        return redirect('accounts:user_list')
    
    target_user = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        # Mettre à jour les permissions
        for module_code, module_name in ModulePermission.MODULES:
            perm, created = ModulePermission.objects.get_or_create(
                user=target_user,
                module=module_code,
            )
            perm.can_view = request.POST.get(f'{module_code}_view') == 'on'
            perm.can_create = request.POST.get(f'{module_code}_create') == 'on'
            perm.can_edit = request.POST.get(f'{module_code}_edit') == 'on'
            perm.can_delete = request.POST.get(f'{module_code}_delete') == 'on'
            perm.can_export = request.POST.get(f'{module_code}_export') == 'on'
            perm.save()
        
        messages.success(request, f'Permissions de {target_user.username} mises à jour avec succès !')
        return redirect('accounts:user_list')
    
    # Initialiser les permissions si elles n'existent pas
    if not ModulePermission.objects.filter(user=target_user).exists():
        ModulePermission.init_default_permissions(target_user)
    
    permissions = ModulePermission.get_user_permissions(target_user)
    
    context = {
        'title': f'Permissions : {target_user.get_full_name() or target_user.username}',
        'target_user': target_user,
        'modules': ModulePermission.MODULES,
        'permissions': permissions,
    }
    return render(request, 'accounts/user_permissions.html', context)


@login_required
def user_reset_permissions(request, pk):
    """Réinitialiser les permissions par défaut selon le rôle."""
    if request.user.role != 'ADMIN':
        messages.error(request, "Seul l'administrateur peut gérer les permissions.")
        return redirect('accounts:user_list')
    
    target_user = get_object_or_404(User, pk=pk)
    
    # Supprimer les permissions existantes
    ModulePermission.objects.filter(user=target_user).delete()
    
    # Recréer avec les valeurs par défaut
    ModulePermission.init_default_permissions(target_user)
    
    messages.success(request, f'Permissions de {target_user.username} réinitialisées avec le rôle {target_user.get_role_display()}.')
    return redirect('accounts:user_permissions', pk=target_user.pk)