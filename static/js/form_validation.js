/**
 * STOCKPRO - Validation de formulaires côté client
 * Validation en temps réel avec feedback visuel
 */

class FormValidator {
    constructor(formId) {
        this.form = document.getElementById(formId);
        this.rules = {};
        this.errors = {};
        this.init();
    }

    init() {
        if (!this.form) return;

        // Validation en temps réel
        this.form.querySelectorAll('input, select, textarea').forEach(field => {
            field.addEventListener('blur', () => this.validateField(field));
            field.addEventListener('input', () => {
                if (field.classList.contains('is-invalid')) {
                    this.validateField(field);
                }
            });
        });

        // Validation à la soumission
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
    }

    addRule(fieldName, rules) {
        this.rules[fieldName] = rules;
    }

    validateField(field) {
        const fieldName = field.name;
        const value = field.value.trim();
        const rules = this.rules[fieldName] || {};
        
        this.clearFieldError(field);

        // Required
        if (rules.required && !value) {
            this.setFieldError(field, rules.requiredMessage || 'Ce champ est obligatoire.');
            return false;
        }

        // Min length
        if (rules.minLength && value.length < rules.minLength) {
            this.setFieldError(field, rules.minLengthMessage || `Minimum ${rules.minLength} caractères.`);
            return false;
        }

        // Max length
        if (rules.maxLength && value.length > rules.maxLength) {
            this.setFieldError(field, rules.maxLengthMessage || `Maximum ${rules.maxLength} caractères.`);
            return false;
        }

        // Email
        if (rules.email && value) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(value)) {
                this.setFieldError(field, rules.emailMessage || 'Email invalide.');
                return false;
            }
        }

        // Phone
        if (rules.phone && value) {
            const phoneRegex = /^\+?[0-9]{8,15}$/;
            if (!phoneRegex.test(value)) {
                this.setFieldError(field, rules.phoneMessage || 'Numéro de téléphone invalide.');
                return false;
            }
        }

        // Number min
        if (rules.min !== undefined && parseFloat(value) < rules.min) {
            this.setFieldError(field, rules.minMessage || `Minimum ${rules.min}.`);
            return false;
        }

        // Number max
        if (rules.max !== undefined && parseFloat(value) > rules.max) {
            this.setFieldError(field, rules.maxMessage || `Maximum ${rules.max}.`);
            return false;
        }

        // Pattern
        if (rules.pattern && value) {
            const regex = new RegExp(rules.pattern);
            if (!regex.test(value)) {
                this.setFieldError(field, rules.patternMessage || 'Format invalide.');
                return false;
            }
        }

        // Custom validation
        if (rules.custom && typeof rules.custom === 'function') {
            const result = rules.custom(value, field);
            if (result !== true) {
                this.setFieldError(field, result || 'Valeur invalide.');
                return false;
            }
        }

        // Match another field
        if (rules.matchField) {
            const matchValue = this.form.querySelector(`[name="${rules.matchField}"]`)?.value;
            if (value !== matchValue) {
                this.setFieldError(field, rules.matchMessage || 'Les valeurs ne correspondent pas.');
                return false;
            }
        }

        return true;
    }

    setFieldError(field, message) {
        field.classList.add('is-invalid');
        
        let feedback = field.parentElement.querySelector('.invalid-feedback');
        if (!feedback) {
            feedback = document.createElement('div');
            feedback.className = 'invalid-feedback';
            field.parentElement.appendChild(feedback);
        }
        feedback.textContent = message;
    }

    clearFieldError(field) {
        field.classList.remove('is-invalid');
        const feedback = field.parentElement.querySelector('.invalid-feedback');
        if (feedback) {
            feedback.textContent = '';
        }
    }

    handleSubmit(e) {
        let isValid = true;
        const fields = this.form.querySelectorAll('input, select, textarea');

        fields.forEach(field => {
            if (!this.validateField(field)) {
                isValid = false;
            }
        });

        if (!isValid) {
            e.preventDefault();
            // Scroll to first error
            const firstError = this.form.querySelector('.is-invalid');
            if (firstError) {
                firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                firstError.focus();
            }
        }
    }

    isValid() {
        let valid = true;
        this.form.querySelectorAll('input, select, textarea').forEach(field => {
            if (!this.validateField(field)) valid = false;
        });
        return valid;
    }
}

window.FormValidator = FormValidator;