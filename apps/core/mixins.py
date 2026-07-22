from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin that requires user to be staff member."""
    
    def test_func(self):
        return self.request.user.is_staff
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect(reverse_lazy('accounts:login'))
        messages.error(self.request, "Vous n'avez pas la permission d'accéder à cette page.")
        return redirect(reverse_lazy('dashboard:index'))


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin that requires user to be superuser."""
    
    def test_func(self):
        return self.request.user.is_superuser
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect(reverse_lazy('accounts:login'))
        messages.error(self.request, "Accès réservé aux administrateurs.")
        return redirect(reverse_lazy('dashboard:index'))


class GroupRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin that requires user to be in specific group(s)."""
    group_required = []
    
    def test_func(self):
        if self.request.user.is_superuser:
            return True
        user_groups = self.request.user.groups.values_list('name', flat=True)
        return any(group in user_groups for group in self.group_required)
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect(reverse_lazy('accounts:login'))
        messages.error(self.request, "Vous n'avez pas les permissions nécessaires.")
        return redirect(reverse_lazy('dashboard:index'))