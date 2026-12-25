"""Initialise le contenu du portfolio.

    python manage.py init_portfolio          # profil + compétences de ton cahier des charges
    python manage.py init_portfolio --demo   # + exemples clairement marqués [EXEMPLE]
"""
from datetime import date

from django.core.management.base import BaseCommand

from portfolio_app.models import Education, Experience, Project, SiteProfile, Skill, Technology

SKILLS = [
    # (nom, catégorie, sigle)
    ("Python", "development", "Py"),
    ("C", "development", "C"),
    ("C#", "development", "C#"),
    ("HTML", "development", "HT"),
    ("CSS", "development", "CS"),
    ("JavaScript", "development", "JS"),
    ("Django", "development", "Dj"),
    ("SQL", "database", "SQL"),
    ("MySQL", "database", "My"),
    ("PostgreSQL", "database", "Pg"),
    ("Git / GitHub", "tools", "Git"),
    ("Linux", "tools", "Lx"),
    ("Visual Studio Code", "tools", "VSC"),
    ("Visual Studio", "tools", "VS"),
]


class Command(BaseCommand):
    help = "Crée le profil et les compétences de départ (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true", help="Ajoute des exemples [EXEMPLE] à remplacer.")

    def handle(self, *args, **options):
        SiteProfile.load()
        for order, (name, category, label) in enumerate(SKILLS):
            Skill.objects.get_or_create(
                name=name, defaults={"category": category, "short_label": label, "display_order": order}
            )
        self.stdout.write(self.style.SUCCESS(f"Profil et {len(SKILLS)} compétences prêts."))

        if options["demo"]:
            self._create_demo()

    def _create_demo(self):
        tech = [Technology.objects.get_or_create(name=n)[0] for n in ("Python", "Django")]
        project, created = Project.objects.get_or_create(
            title="[EXEMPLE] Mon premier projet",
            defaults={
                "description": "[EXEMPLE] Description courte à remplacer depuis l'administration.",
                "long_description": "[EXEMPLE] Présentation complète du projet.",
                "objectives": "[EXEMPLE] Objectifs du projet.",
                "problem_statement": "[EXEMPLE] Problématique rencontrée.",
                "features": "[EXEMPLE] Fonctionnalité 1\n[EXEMPLE] Fonctionnalité 2",
                "challenges": "[EXEMPLE] Difficultés rencontrées.",
                "solutions": "[EXEMPLE] Solutions apportées.",
                "category": Project.Category.PERSONAL,
                "created_at": date.today(),
            },
        )
        if created:
            project.technologies.set(tech)
        Experience.objects.get_or_create(
            title="[EXEMPLE] Intitulé du poste",
            company="[EXEMPLE] Entreprise",
            defaults={"start_date": date.today(), "description": "[EXEMPLE] Date fictive, à remplacer."},
        )
        Education.objects.get_or_create(
            degree="[EXEMPLE] Diplôme",
            institution="[EXEMPLE] Établissement",
            defaults={"start_date": date.today(), "description": "[EXEMPLE] Date fictive, à remplacer."},
        )
        self.stdout.write(self.style.WARNING("Exemples [EXEMPLE] créés : remplace-les ou supprime-les dans l'admin."))
