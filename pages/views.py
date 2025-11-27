# pages/views.py

import logging
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.conf import settings
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
from .models import Blog
from .forms import ContactForm
from .plan_data import get_plan_by_slug
import json
import os

# This line creates the logger object.
logger = logging.getLogger(__name__)

def get_level_meta(level):
    """Helper to determine badge color and text."""
    if level <= 2:
        return {'text': 'Low', 'class': 'coral', 'bars': 1}
    if level == 3:
        return {'text': 'Medium', 'class': 'gold', 'bars': 2}
    return {'text': 'High', 'class': 'teal', 'bars': 3}

@csrf_exempt
def support_submit(request):
    if request.method == 'POST':
        token = request.POST.get("cf-turnstile-response")
        verify_url = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
        data = {"secret": settings.TURNSTILE_SECRET_KEY, "response": token}
        result = requests.post(verify_url, data=data).json()

        if not result.get("success"):
            return JsonResponse({"status": "error", "message": "CAPTCHA failed. Please try again."})

        name = request.POST.get('name')
        email = request.POST.get('email')
        topic = request.POST.get('topic')
        message = request.POST.get('message')

        body = (
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Topic: {topic}\n\n"
            f"Message:\n{message}"
        )

        try:
            send_mail(
                f"Support Request: {topic}",
                body,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_US_EMAIL],
                fail_silently=False,
            )
            return JsonResponse({"status": "success", "message": "Your support request has been sent successfully!"})
        except Exception as e:
            logger.error(f"Failed to send support email: {e}")
            return JsonResponse({"status": "error", "message": "Error sending email. Please try again later."})

    return JsonResponse({"status": "error", "message": "Invalid request method."})

def index(request):
    latest_posts = Blog.objects.filter(draft=False)[:4]

    context = { 'latest_posts': latest_posts }

    return render(request, "pages/index.html", context)


def about(request):
    return render(request, "pages/about.html")

def contact(request):
    if request.method == 'POST':
        # Create a form instance and populate it with data from the request
        form = ContactForm(request.POST)

        # Check if the form is valid
        if form.is_valid():
            # Process the form data
            cd = form.cleaned_data
            subject = 'Contact Inquiry from Website'

            # Prepare email body
            body = (
                f"First Name: {cd.get('first_name')}\n"
                f"Last Name: {cd.get('last_name')}\n"
                f"Phone: {cd.get('phone')}\n"
                f"Email: {cd.get('email')}\n\n"
                f"Message:\n{cd.get('message')}"
            )

            try:
                # Send the email
                send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL, # Sender's email (from your settings)
                    [settings.CONTACT_US_EMAIL],    # Recipient's email (add to settings)
                    fail_silently=False,
                )
                # Add a success message
                messages.success(request, "Your message has been sent successfully. Thank you!")
                # Redirect to the same page to prevent form resubmission
                return redirect('contact')
            except Exception as e:
                # Handle potential mail server errors
                messages.error(request, "Sorry, something went wrong and we couldn't send your message.")
                logger.error(f"Failed to send contact email: {e}")

    else:
        # If it's a GET request, create a blank form
        form = ContactForm()

    return render(request, "pages/contact.html", {'form': form})

# This is now the ONLY blog function. The old static one is gone.
def blog(request):
    logger.debug("--- Blog view started ---")

    # Filter to only show published posts
    all_posts_list = Blog.objects.filter(draft=False)

    paginator = Paginator(all_posts_list, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    logger.debug(f"Displaying page {page_obj.number} of {paginator.num_pages} ({all_posts_list.count()} total posts found).")

    context = { 'page_obj': page_obj }

    return render(request, "pages/blog.html", context)

def services(request):
    from .plan_data import load_plan_data

    # Get all plans
    all_plans = load_plan_data()

    context = {
        'all_plans': all_plans
    }

    return render(request, "pages/services.html", context)

def for_agencies(request):
    return render(request, "pages/for-agencies.html")

def service_single(request):
    return render(request, "pages/service-single.html")

def plan_detail(request, slug):
    """Dynamic plan detail page based on slug from plan data JSON"""
    plan = get_plan_by_slug(slug)

    if not plan:
        # If plan not found, return 404
        from django.http import Http404
        raise Http404("Plan not found")

    context = {
        'plan': plan,
        'meta_description': plan.get('shortDescription', plan.get('description', ''))[:160],
    }

    return render(request, "pages/service-single.html", context)

def faq(request):
    return render(request, "pages/faq.html")


def blog_single(request, slug):
    post = get_object_or_404(Blog, slug=slug, draft=False)
    context = { 'post': post }

    return render(request, "pages/blog-single.html", context)

def pricing(request):
    return render(request, "pages/pricing.html")

def case_study(request):
    return render(request, "pages/case-study.html")

def case_study_single(request):
    return render(request, "pages/case-study-single.html")

def marketing_plans(request):
    from .plan_data import get_plans_by_type
    from .hero_content import get_hero_content

    marketing_plans_list = get_plans_by_type('marketing')
    latest_posts = Blog.objects.filter(draft=False)[:4]
    hero_content = get_hero_content('marketing')
    file_path = os.path.join(settings.BASE_DIR, 'static', 'data', 'examples.json')
    examples = []

    logger.info(f"Looking for examples.json at: {file_path}")
    logger.info(f"File exists: {os.path.exists(file_path)}")

    try:
        with open(file_path, 'r') as f:
            examples_data = json.load(f)

        # Map detail levels to numeric values
        level_map = {'low': 2, 'medium': 3, 'high': 4}

        for example in examples_data:
            # Determine type_slug based on type
            type_name = example.get('type', '')
            if 'Business' in type_name:
                type_slug = 'business'
            elif 'Marketing' in type_name:
                type_slug = 'marketing'
            elif 'Financial' in type_name:
                type_slug = 'financial'
            else:
                type_slug = 'business'  # default

            detail_level = example.get('detailLevel', {})
            strategic_level = level_map.get(detail_level.get('strategic', 'medium'), 3)
            tactical_level = level_map.get(detail_level.get('tactical', 'medium'), 3)

            plan = {
                'title': example.get('plan-title', ''),
                'subtitle': example.get('template', ''),
                'description': example.get('shortDescription', ''),
                'type': type_name,
                'type_slug': type_slug,
                'sectors': example.get('sectors', []),
                'time': example.get('time', 'N/A'),
                'pages': example.get('pageCount', 'N/A'),
                'strategicLevel': strategic_level,
                'tacticalLevel': tactical_level,
                'strat_meta': get_level_meta(strategic_level),
                'tact_meta': get_level_meta(tactical_level),
            }

            examples.append(plan)

    except FileNotFoundError:
        examples = []
    except Exception as e:
        import traceback
        logger.error(traceback.format_exc())
        examples = []

    logger.info(f"Context 'plans' will have {len(examples)} items")

    context = {
        'marketing_plans': marketing_plans_list, # Your original "plans"
        'latest_posts': latest_posts,
        'plans': examples,                       # Business plan examples for the table
        'hero': hero_content,                    # Hero content from TinyDB
    }

    return render(request, "pages/marketing-plans.html", context)

def business_plans(request):
    from .hero_content import get_hero_content

    latest_posts = Blog.objects.filter(draft=False)[:4]
    hero_content = get_hero_content('business')

    context = {
        'latest_posts': latest_posts,
        'hero': hero_content,
    }

    return render(request, "pages/business-plans.html", context)

def image_gallery(request):
    return render(request, "pages/image-gallery.html")

def video_gallery(request):
    return render(request, "pages/video-gallery.html")

def team(request):
    return render(request, "pages/team.html")

def team_single(request):
    return render(request, "pages/team-single.html")

def testimonials(request):
    return render(request, "pages/testimonials.html")

def consultants(request):
    return render(request, "pages/consultants.html")

def project_single(request):
    return render(request, "pages/project-single.html")

def custom_404(request, exception):
    return render(request, "pages/404.html", status=404)

def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /support/submit/",
        "",
        f"Sitemap: {request.scheme}://{request.get_host()}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

# Hero Content Management Views
from .hero_content import get_all_hero_content, get_hero_content, update_hero_content

def hero_admin(request):
    """View and edit hero content - No authentication required."""
    # Get all hero content
    heroes = get_all_hero_content()

    # Handle form submission
    if request.method == 'POST':
        hero_type = request.POST.get('hero_type')
        if hero_type:
            updates = {
                'subtitle': request.POST.get('subtitle', ''),
                'title': request.POST.get('title', ''),
                'paragraph': request.POST.get('paragraph', ''),
                'cta_text': request.POST.get('cta_text', ''),
                'cta_url': request.POST.get('cta_url', ''),
                'enabled': request.POST.get('enabled') == 'on',
            }

            # Add type-specific fields
            if hero_type == 'business':
                updates['secondary_cta_text'] = request.POST.get('secondary_cta_text', '')
                updates['secondary_cta_url'] = request.POST.get('secondary_cta_url', '')
            elif hero_type == 'marketing':
                updates['satisfaction_text'] = request.POST.get('satisfaction_text', '')
                updates['trust_text'] = request.POST.get('trust_text', '')

            if update_hero_content(hero_type, updates):
                messages.success(request, f'Successfully updated {hero_type} hero content!')
            else:
                messages.error(request, f'Failed to update {hero_type} hero content.')

            return redirect('hero_admin')

    context = {
        'heroes': heroes,
        'page_title': 'Hero Content Management',
        'breadcrumbs': [
            {'name': 'Home', 'url': 'index'},
            {'name': 'Hero Content Management', 'url': None},
        ],
    }
    return render(request, "pages/hero-admin.html", context)

# Dynamic Landing Pages System
from .landing_pages import (
    get_landing_page_by_slug,
    get_all_landing_pages,
    create_landing_page,
    update_landing_page,
    delete_landing_page,
    clone_landing_page,
    get_available_base_templates
)

def dynamic_landing_page(request, slug):
    """
    Serve dynamic landing pages from TinyDB.

    This view looks up the slug in landing_pages.json and renders
    the appropriate template with content overrides.
    """
    page = get_landing_page_by_slug(slug)

    if not page or not page.get('enabled', True):
        # Page not found or disabled
        from django.http import Http404
        raise Http404("Landing page not found")

    # Determine which view function to call based on base_template
    base_template = page.get('base_template', 'business-plans')

    # Get the base context from the appropriate view
    if base_template == 'marketing-plans':
        from .plan_data import get_plans_by_type
        marketing_plans_list = get_plans_by_type('marketing')
        latest_posts = Blog.objects.filter(draft=False)[:4]

        context = {
            'marketing_plans': marketing_plans_list,
            'latest_posts': latest_posts,
            'plans': [],  # Could load examples if needed
        }
        template_name = "pages/marketing-plans.html"

    elif base_template == 'business-plans':
        latest_posts = Blog.objects.filter(draft=False)[:4]
        context = {
            'latest_posts': latest_posts,
        }
        template_name = "pages/business-plans.html"

    elif base_template == 'home':
        context = {}
        template_name = "pages/index.html"

    else:
        # Default to business plans
        latest_posts = Blog.objects.filter(draft=False)[:4]
        context = {
            'latest_posts': latest_posts,
        }
        template_name = "pages/business-plans.html"

    # Create hero content overrides
    hero_overrides = {}
    if page.get('hero_subtitle'):
        hero_overrides['subtitle'] = page['hero_subtitle']
    if page.get('hero_title'):
        hero_overrides['title'] = page['hero_title']
    if page.get('hero_paragraph'):
        hero_overrides['paragraph'] = page['hero_paragraph']
    if page.get('hero_cta_text'):
        hero_overrides['cta_text'] = page['hero_cta_text']
    if page.get('hero_cta_url'):
        hero_overrides['cta_url'] = page['hero_cta_url']

    # Business plan specific fields
    if page.get('hero_secondary_cta_text'):
        hero_overrides['secondary_cta_text'] = page['hero_secondary_cta_text']
    if page.get('hero_secondary_cta_url'):
        hero_overrides['secondary_cta_url'] = page['hero_secondary_cta_url']

    # Marketing plan specific fields
    if page.get('hero_satisfaction_text'):
        hero_overrides['satisfaction_text'] = page['hero_satisfaction_text']
    if page.get('hero_trust_text'):
        hero_overrides['trust_text'] = page['hero_trust_text']

    hero_overrides['enabled'] = True

    # Add to context
    context['hero'] = hero_overrides
    context['landing_page'] = page
    context['page_title'] = page.get('page_title', '')
    context['meta_description'] = page.get('meta_description', '')
    context['meta_keywords'] = page.get('meta_keywords', '')

    return render(request, template_name, context)


def landing_pages_admin(request):
    """Admin interface for managing landing pages."""
    # Handle form submissions
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create':
            slug = request.POST.get('slug', '').strip()
            base_template = request.POST.get('base_template')

            if slug and base_template:
                config = {
                    'page_title': request.POST.get('page_title', ''),
                    'meta_description': request.POST.get('meta_description', ''),
                    'meta_keywords': request.POST.get('meta_keywords', ''),
                    'hero_subtitle': request.POST.get('hero_subtitle', ''),
                    'hero_title': request.POST.get('hero_title', ''),
                    'hero_paragraph': request.POST.get('hero_paragraph', ''),
                    'hero_cta_text': request.POST.get('hero_cta_text', ''),
                    'hero_cta_url': request.POST.get('hero_cta_url', ''),
                    'hero_secondary_cta_text': request.POST.get('hero_secondary_cta_text', ''),
                    'hero_secondary_cta_url': request.POST.get('hero_secondary_cta_url', ''),
                    'hero_satisfaction_text': request.POST.get('hero_satisfaction_text', ''),
                    'hero_trust_text': request.POST.get('hero_trust_text', ''),
                    'variant_name': request.POST.get('variant_name', ''),
                    'analytics_id': request.POST.get('analytics_id', ''),
                    'notes': request.POST.get('notes', ''),
                    'enabled': request.POST.get('enabled') == 'on',
                }

                if create_landing_page(slug, base_template, config):
                    messages.success(request, f'Successfully created landing page: /{slug}/')
                else:
                    messages.error(request, f'Failed to create page. Slug "{slug}" may already exist.')

        elif action == 'edit':
            slug = request.POST.get('slug')
            if slug:
                updates = {
                    'page_title': request.POST.get('page_title', ''),
                    'meta_description': request.POST.get('meta_description', ''),
                    'meta_keywords': request.POST.get('meta_keywords', ''),
                    'hero_subtitle': request.POST.get('hero_subtitle', ''),
                    'hero_title': request.POST.get('hero_title', ''),
                    'hero_paragraph': request.POST.get('hero_paragraph', ''),
                    'hero_cta_text': request.POST.get('hero_cta_text', ''),
                    'hero_cta_url': request.POST.get('hero_cta_url', ''),
                    'hero_secondary_cta_text': request.POST.get('hero_secondary_cta_text', ''),
                    'hero_secondary_cta_url': request.POST.get('hero_secondary_cta_url', ''),
                    'hero_satisfaction_text': request.POST.get('hero_satisfaction_text', ''),
                    'hero_trust_text': request.POST.get('hero_trust_text', ''),
                    'variant_name': request.POST.get('variant_name', ''),
                    'analytics_id': request.POST.get('analytics_id', ''),
                    'notes': request.POST.get('notes', ''),
                    'enabled': request.POST.get('enabled') == 'on',
                }

                if update_landing_page(slug, updates):
                    messages.success(request, f'Successfully updated landing page: /{slug}/')
                else:
                    messages.error(request, f'Failed to update page.')

        elif action == 'delete':
            slug = request.POST.get('slug')
            if slug and delete_landing_page(slug):
                messages.success(request, f'Successfully deleted landing page: /{slug}/')
            else:
                messages.error(request, 'Failed to delete page.')

        elif action == 'clone':
            source_slug = request.POST.get('source_slug')
            new_slug = request.POST.get('new_slug', '').strip()
            variant_name = request.POST.get('variant_name', '')

            if source_slug and new_slug:
                if clone_landing_page(source_slug, new_slug, variant_name):
                    messages.success(request, f'Successfully cloned /{source_slug}/ to /{new_slug}/')
                else:
                    messages.error(request, 'Failed to clone page. Check that source exists and new slug is available.')

        return redirect('landing_pages_admin')

    # GET request - show list
    pages = get_all_landing_pages()
    templates = get_available_base_templates()

    context = {
        'pages': pages,
        'templates': templates,
        'page_title': 'Landing Pages Management',
        'breadcrumbs': [
            {'name': 'Home', 'url': 'index'},
            {'name': 'Landing Pages Management', 'url': None},
        ],
    }

    return render(request, "pages/landing-pages-admin.html", context)