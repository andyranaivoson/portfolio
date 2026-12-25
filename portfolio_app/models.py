"""Modèles du portfolio.

Tout ce qui est affiché sur le site se modifie depuis Django Admin :
profil, projets, compétences, expériences, formations.
"""
from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .validators import validate_file_size

IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]


def _validate_date_range(start_date, end_date):
    if start_date and end_date and end_date < start_date:
        raise ValidationError({"end_date": "La date de fin doit être postérieure à la date de début."})


class SiteProfile(models.Model):
    """Informations personnelles affichées sur le site (une seule fiche).

    Les valeurs par défaut sont des PLACEHOLDERS clairement identifiables :
    remplace-les dans Django Admin > Profil du site.
    """

    first_name = models.CharField("Prénom", max_length=60, default="[À COMPLÉTER : prénom]")
    last_name = models.CharField("Nom", max_length=60, default="[À COMPLÉTER : nom]")
    initials = models.CharField("Initiales (logo)", max_length=3, default="PN")
    headline = models.CharField(
        "Métier / spécialisation", max_length=120, default="[À COMPLÉTER : ma spécialisation]"
    )
    tagline = models.CharField(
        "Phrase d'accroche",
        max_length=255,
        default="[À COMPLÉTER : ma phrase d'accroche]",
        help_text="Exemple temporaire dans le cahier des charges, à remplacer par ton propre texte.",
    )
    photo = models.ImageField(
        "Photo personnelle",
        upload_to="profile/",
        blank=True,
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS), validate_file_size],
    )
    photo_alt = models.CharField("Texte alternatif de la photo", max_length=150, blank=True)
    cv_file = models.FileField(
        "CV (PDF)",
        upload_to="cv/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"]), validate_file_size],
    )

    about_text = models.TextField(
        "Présentation personnelle", default="[À COMPLÉTER : ma présentation personnelle]"
    )
    developer_profile = models.TextField(
        "Mon profil de développeur", default="[À COMPLÉTER : mon profil de développeur]"
    )
    academic_background = models.TextField(
        "Parcours académique", default="[À COMPLÉTER : mon parcours académique]"
    )
    current_education = models.CharField(
        "Formation actuelle", max_length=200, default="[À COMPLÉTER : ma formation actuelle]"
    )
    career_goals = models.TextField(
        "Objectifs professionnels", default="[À COMPLÉTER : mes objectifs professionnels]"
    )
    interests = models.TextField(
        "Centres d'intérêt",
        default="[À COMPLÉTER : mes centres d'intérêt]",
        help_text="Un centre d'intérêt par ligne.",
    )

    contact_email = models.EmailField("E-mail public", default="a-completer@example.com")
    linkedin_url = models.URLField("LinkedIn", blank=True)
    github_url = models.URLField("GitHub", blank=True)

    class Meta:
        verbose_name = "Profil du site"
        verbose_name_plural = "Profil du site"

    def __str__(self):
        return f"Profil de {self.full_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def interest_list(self):
        return [line.strip() for line in self.interests.splitlines() if line.strip()]

    @classmethod
    def load(cls):
        """Renvoie l'unique fiche profil (créée avec les placeholders si absente)."""
        profile, _ = cls.objects.get_or_create(pk=1)
        return profile

    def save(self, *args, **kwargs):
        self.pk = 1  # garantit qu'il n'existe qu'une seule fiche
        super().save(*args, **kwargs)


class Technology(models.Model):
    """Technologie réutilisable (Python, Django...) associée aux projets."""

    name = models.CharField("Nom", max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Technologie"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "tech"
        super().save(*args, **kwargs)


class Project(models.Model):
    class Category(models.TextChoices):
        WEB = "web", "Développement web"
        APP = "app", "Applications"
        DATABASE = "database", "Bases de données"
        PERSONAL = "personal", "Projets personnels"
        ACADEMIC = "academic", "Projets académiques"

    title = models.CharField("Titre", max_length=120)
    slug = models.SlugField("Slug (URL)", max_length=140, unique=True, blank=True)
    description = models.CharField("Description courte", max_length=255)
    long_description = models.TextField("Présentation complète", blank=True)
    objectives = models.TextField("Objectifs", blank=True)
    problem_statement = models.TextField("Problématique", blank=True)
    features = models.TextField("Fonctionnalités", blank=True, help_text="Une fonctionnalité par ligne.")
    challenges = models.TextField("Difficultés rencontrées", blank=True)
    solutions = models.TextField("Solutions apportées", blank=True)
    image = models.ImageField(
        "Image principale / capture d'écran",
        upload_to="projects/",
        blank=True,
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS), validate_file_size],
    )
    image_alt = models.CharField("Texte alternatif de l'image", max_length=150, blank=True)
    technologies = models.ManyToManyField(Technology, blank=True, related_name="projects")
    category = models.CharField("Catégorie", max_length=20, choices=Category.choices, default=Category.WEB)
    github_url = models.URLField("Lien GitHub", blank=True)
    live_url = models.URLField("Lien du projet en ligne", blank=True)
    created_at = models.DateField("Date du projet", default=date.today)
    is_featured = models.BooleanField("Mis en avant", default=False)
    is_published = models.BooleanField("Publié", default=True)
    display_order = models.PositiveIntegerField("Ordre d'affichage", default=0)

    class Meta:
        ordering = ["-is_featured", "display_order", "-created_at"]
        verbose_name = "Projet"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", kwargs={"slug": self.slug})

    @property
    def feature_list(self):
        return [line.strip() for line in self.features.splitlines() if line.strip()]

    def _build_unique_slug(self):
        base = slugify(self.title) or "projet"
        slug, counter = base, 2
        while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base}-{counter}"
            counter += 1
        return slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._build_unique_slug()
        super().save(*args, **kwargs)


class ProjectImage(models.Model):
    """Image supplémentaire d'un projet (galerie de la page de détail)."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(
        "Image",
        upload_to="projects/gallery/",
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS), validate_file_size],
    )
    alt_text = models.CharField("Texte alternatif", max_length=150)
    caption = models.CharField("Légende", max_length=200, blank=True)
    display_order = models.PositiveIntegerField("Ordre", default=0)

    class Meta:
        ordering = ["display_order", "id"]
        verbose_name = "Image de projet"
        verbose_name_plural = "Images de projet"

    def __str__(self):
        return f"{self.project.title} : {self.alt_text}"


class Skill(models.Model):
    class Category(models.TextChoices):
        DEVELOPMENT = "development", "Développement"
        DATABASE = "database", "Bases de données"
        TOOLS = "tools", "Outils et environnements"

    name = models.CharField("Nom", max_length=60)
    category = models.CharField("Catégorie", max_length=20, choices=Category.choices)
    description = models.CharField("Description", max_length=200, blank=True)
    short_label = models.CharField(
        "Sigle (pastille)",
        max_length=3,
        blank=True,
        help_text="2 ou 3 caractères affichés dans la pastille. Vide = initiales automatiques.",
    )
    display_order = models.PositiveIntegerField("Ordre d'affichage", default=0)

    class Meta:
        ordering = ["category", "display_order", "name"]
        verbose_name = "Compétence"

    def __str__(self):
        return self.name

    @property
    def badge(self):
        return self.short_label or self.name[:2]


class Experience(models.Model):
    class ExperienceType(models.TextChoices):
        JOB = "job", "Emploi"
        INTERNSHIP = "internship", "Stage"
        APPRENTICESHIP = "apprenticeship", "Alternance"
        ACADEMIC_PROJECT = "academic_project", "Projet académique"
        OTHER = "other", "Autre"

    title = models.CharField("Intitulé", max_length=120)
    company = models.CharField("Entreprise / structure", max_length=120)
    description = models.TextField("Description", blank=True)
    start_date = models.DateField("Date de début")
    end_date = models.DateField("Date de fin", null=True, blank=True, help_text="Vide = en cours.")
    experience_type = models.CharField(
        "Type", max_length=20, choices=ExperienceType.choices, default=ExperienceType.JOB
    )

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "Expérience"

    def __str__(self):
        return f"{self.title} ({self.company})"

    def clean(self):
        _validate_date_range(self.start_date, self.end_date)


class Education(models.Model):
    institution = models.CharField("Établissement", max_length=150)
    degree = models.CharField("Diplôme / formation", max_length=150)
    description = models.TextField("Description", blank=True)
    start_date = models.DateField("Date de début")
    end_date = models.DateField("Date de fin", null=True, blank=True, help_text="Vide = en cours.")

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "Formation"

    def __str__(self):
        return f"{self.degree} ({self.institution})"

    def clean(self):
        _validate_date_range(self.start_date, self.end_date)


class ContactMessage(models.Model):
    name = models.CharField("Nom", max_length=100)
    email = models.EmailField("E-mail")
    subject = models.CharField("Objet", max_length=150)
    message = models.TextField("Message")
    created_at = models.DateTimeField("Reçu le", auto_now_add=True)
    is_read = models.BooleanField("Lu", default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"

    def __str__(self):
        return f"{self.subject} : {self.name}"
