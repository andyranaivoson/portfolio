from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Formulaire de contact avec champ piège (honeypot) anti-spam."""

    # Champ invisible pour l'humain : s'il est rempli, c'est un robot.
    website = forms.CharField(required=False, label="Site web")

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name", "maxlength": 100}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "subject": forms.TextInput(attrs={"maxlength": 150}),
            "message": forms.Textarea(attrs={"rows": 6}),
        }
        error_messages = {
            "name": {"required": "Indique ton nom."},
            "email": {"required": "Indique ton adresse e-mail.", "invalid": "Cette adresse e-mail n'est pas valide."},
            "subject": {"required": "Indique l'objet de ton message."},
            "message": {"required": "Écris ton message."},
        }

    def clean_name(self):
        return self.cleaned_data["name"].strip()

    def clean_subject(self):
        subject = self.cleaned_data["subject"].strip()
        if "\n" in subject or "\r" in subject:
            raise forms.ValidationError("L'objet doit tenir sur une seule ligne.")
        return subject

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Le message doit contenir au moins 10 caractères.")
        if len(message) > 5000:
            raise forms.ValidationError("Le message ne doit pas dépasser 5000 caractères.")
        return message

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Envoi refusé.")
        return ""
