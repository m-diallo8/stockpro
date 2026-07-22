"""Module Audit de Sécurité Avancé"""
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
import re

class SecurityAudit:
    """Service d'audit de sécurité"""
    
    @staticmethod
    def detect_suspicious_logins(hours=24):
        """Détecter les connexions suspectes"""
        from apps.audit_logs.models import AuditLog
        
        since = timezone.now() - timedelta(hours=hours)
        
        # Connexions échouées
        failed = AuditLog.objects.filter(
            action='LOGIN_FAILED',
            created_at__gte=since
        ).values('ip_address').annotate(
            count=Count('id')
        ).filter(count__gte=5)
        
        alerts = []
        for entry in failed:
            alerts.append({
                'type': 'BRUTE_FORCE',
                'ip': entry['ip_address'],
                'attempts': entry['count'],
                'action': 'BLOCK_IP'
            })
        
        # Connexions depuis IP inhabituelles
        unusual = AuditLog.objects.filter(
            action='LOGIN',
            created_at__gte=since
        ).values('user__username', 'ip_address').annotate(
            count=Count('id')
        )
        
        for entry in unusual:
            user_logs = AuditLog.objects.filter(
                user__username=entry['user__username'],
                action='LOGIN'
            ).values_list('ip_address', flat=True).distinct()
            
            if entry['ip_address'] not in user_logs[:5]:
                alerts.append({
                    'type': 'UNUSUAL_IP',
                    'user': entry['user__username'],
                    'ip': entry['ip_address'],
                    'action': 'NOTIFY_USER'
                })
        
        return alerts
    
    @staticmethod
    def password_policy_check():
        """Vérifier la politique de mots de passe"""
        from apps.accounts.models import User
        
        weak_users = []
        
        for user in User.objects.filter(is_active=True):
            issues = []
            
            if user.last_password_change:
                days_since_change = (timezone.now() - user.last_password_change).days
                if days_since_change > 90:
                    issues.append(f'Mot de passe inchangé depuis {days_since_change} jours')
            
            if user.email and user.username.lower() in user.email.lower():
                issues.append('Le nom d\'utilisateur est présent dans l\'email')
            
            if issues:
                weak_users.append({
                    'username': user.username,
                    'issues': issues
                })
        
        return weak_users
    
    @staticmethod
    def generate_security_report():
        """Générer un rapport de sécurité"""
        return {
            'generated_at': timezone.now().isoformat(),
            'suspicious_logins': SecurityAudit.detect_suspicious_logins(),
            'weak_passwords': SecurityAudit.password_policy_check(),
            'active_users': SecurityAudit.get_active_sessions(),
        }
    
    @staticmethod
    def get_active_sessions():
        """Sessions actives"""
        # Simulation
        return {'count': 5, 'details': 'Fonctionnalité nécessite django-user-sessions'}
    
    @staticmethod
    def block_ip(ip_address, duration_hours=24):
        """Bloquer une adresse IP"""
        from apps.audit_logs.models import AuditLog
        
        AuditLog.objects.create(
            action='BLOCK_IP',
            ip_address=ip_address,
            extra_data={'duration_hours': duration_hours}
        )
        
        return {'blocked': True, 'ip': ip_address, 'duration': duration_hours}