import logging

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.db import DatabaseError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import ContactForm
from .models import Education, Experience, Project, Skill, Technology

logger = logging.getLogger(__name__)

# Les compétences sont rangées comme une équipe : attaque, milieu, défense.
PITCH_LINES = [
    (Skill.Category.DEVELOPMENT, "Attaque", "Développement"),
    (Skill.Category.TOOLS, "Milieu", "Outils et environnements"),
    (Skill.Category.DATABASE, "Défense", "Bases de données"),
]


def _skill_lines():
    skills = Skill.objects.all()
    return [
        {"role": role, "label": label, "skills": [s for s in skills if s.category == key]}
        for key, role, label in PITCH_LINES
        if any(s.category == key for s in skills)
    ]


def _projects_context():
    projects = list(Project.objects.filter(is_published=True).prefetch_related("technologies"))
    labels = dict(Project.Category.choices)
    used_categories = []
    for project in projects:
        if project.category not in [key for key, _ in used_categories]:
            used_categories.append((project.category, labels[project.category]))
    return {"projects": projects, "project_categories": used_categories, "active": "projects"}


def home(request):
    """Page d'entrée : le « terrain » avec les bulles vers les autres pages."""
    dev_skills = Skill.objects.filter(category=Skill.Category.DEVELOPMENT)[:8]
    return render(request, "home.html", {"dev_skills": dev_skills, "active": "home"})


def about(request):
    stats = [
        ("Projets", Project.objects.filter(is_published=True).count()),
        ("Technologies", Technology.objects.filter(projects__is_published=True).distinct().count()),
        ("Compétences", Skill.objects.count()),
        ("Expériences", Experience.objects.count()),
    ]
    return render(request, "about.html", {"stats": stats, "active": "about"})


def skills(request):
    return render(request, "skills.html", {"skill_lines": _skill_lines(), "active": "skills"})


def projects(request):
    return render(request, "projects.html", _projects_context())


def experience(request):
    context = {
        "experiences": Experience.objects.all(),
        "educations": Education.objects.all(),
        "active": "experience",
    }
    return render(request, "experience.html", context)


def _client_ip(request):
    return request.META.get("REMOTE_ADDR", "unknown")


def _is_rate_limited(request):
    """Limite le nombre d'envois par IP et par heure (cache local)."""
    key = f"contact-rate:{_client_ip(request)}"
    count = cache.get(key, 0)
    return count >= settings.CONTACT_RATE_LIMIT


def _register_submission(request):
    key = f"contact-rate:{_client_ip(request)}"
    try:
        cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=3600)


def _notify_by_email(contact_message):
    """Envoi facultatif. Son échec n'annule jamais l'enregistrement."""
    if not settings.CONTACT_NOTIFY_EMAIL:
        return
    try:
        send_mail(
            subject=f"[Portfolio] {contact_message.subject}",
            message=f"De : {contact_message.name} <{contact_message.email}>\n\n{contact_message.message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_NOTIFY_EMAIL],
        )
    except Exception:  # noqa: BLE001 - on journalise, le message est déjà en base
        logger.exception("Échec de l'envoi de la notification e-mail de contact.")


def _contact_page(request, form, status=200):
    return render(request, "contact.html", {"contact_form": form, "active": "contact"}, status=status)


@require_http_methods(["GET", "POST"])
def contact(request):
    if request.method == "GET":
        return _contact_page(request, ContactForm())

    if _is_rate_limited(request):
        messages.error(request, "Trop de messages envoyés. Réessaie dans une heure.")
        return redirect("contact")

    form = ContactForm(request.POST)
    if form.is_valid():
        try:
            contact_message = form.save()
        except DatabaseError:
            logger.exception("Impossible d'enregistrer le message de contact.")
            messages.error(request, "Ton message n'a pas pu être enregistré. Réessaie plus tard.")
            return _contact_page(request, form, status=500)
        _register_submission(request)
        _notify_by_email(contact_message)
        messages.success(request, "Message envoyé. Merci, je te réponds dès que possible.")
        return redirect("contact")

    messages.error(request, "Le message n'a pas été envoyé. Corrige les champs signalés.")
    return _contact_page(request, form, status=400)


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.prefetch_related("technologies", "gallery"), slug=slug, is_published=True
    )
    ordered_slugs = list(Project.objects.filter(is_published=True).values_list("slug", flat=True))
    index = ordered_slugs.index(project.slug)
    previous_project = (
        Project.objects.filter(slug=ordered_slugs[index - 1]).first() if index > 0 else None
    )
    next_project = (
        Project.objects.filter(slug=ordered_slugs[index + 1]).first()
        if index < len(ordered_slugs) - 1
        else None
    )
    return render(
        request,
        "project_detail.html",
        {
            "project": project,
            "previous_project": previous_project,
            "next_project": next_project,
            "active": "projects",
        },
    )


def page_not_found(request, exception):
    return render(request, "404.html", status=404)


def server_error(request):
    # Rendu volontairement sans context processor : la base peut être en cause.
    return render(request, "500.html", status=500)
