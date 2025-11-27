# pages/landing_pages.py

import os
from datetime import datetime
from tinydb import TinyDB, Query
from django.conf import settings

# Define the path for the TinyDB database
DB_PATH = os.path.join(settings.BASE_DIR, 'data', 'landing_pages.json')

# Ensure the data directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Initialize TinyDB
db = TinyDB(DB_PATH)
LandingPage = Query()


def get_available_base_templates():
    """Returns list of available base templates for landing pages."""
    return [
        {
            'key': 'business-plans',
            'name': 'Business Plans Page',
            'description': 'Business planning hero and content',
            'view': 'business_plans'
        },
        {
            'key': 'marketing-plans',
            'name': 'Marketing Plans Page',
            'description': 'Marketing planning hero and content',
            'view': 'marketing_plans'
        },
        {
            'key': 'home',
            'name': 'Homepage',
            'description': 'Main homepage layout',
            'view': 'index'
        }
    ]


def create_landing_page(slug, base_template, config):
    """
    Create a new landing page.

    Args:
        slug (str): URL slug (e.g., 'business-plans-saas')
        base_template (str): Base template key (e.g., 'business-plans')
        config (dict): Configuration with overrides

    Returns:
        dict: Created landing page or None if slug exists
    """
    # Check if slug already exists
    if db.search(LandingPage.slug == slug):
        return None

    landing_page = {
        'slug': slug,
        'base_template': base_template,
        'enabled': config.get('enabled', True),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat(),

        # SEO fields
        'page_title': config.get('page_title', ''),
        'meta_description': config.get('meta_description', ''),
        'meta_keywords': config.get('meta_keywords', ''),

        # Hero content overrides
        'hero_subtitle': config.get('hero_subtitle', ''),
        'hero_title': config.get('hero_title', ''),
        'hero_paragraph': config.get('hero_paragraph', ''),
        'hero_cta_text': config.get('hero_cta_text', ''),
        'hero_cta_url': config.get('hero_cta_url', ''),

        # Additional overrides (can be expanded)
        'custom_css': config.get('custom_css', ''),
        'analytics_id': config.get('analytics_id', ''),
        'variant_name': config.get('variant_name', ''),

        # Notes for tracking
        'notes': config.get('notes', ''),
    }

    doc_id = db.insert(landing_page)
    landing_page['id'] = doc_id
    return landing_page


def get_landing_page_by_slug(slug):
    """
    Retrieve landing page by slug.

    Args:
        slug (str): URL slug

    Returns:
        dict: Landing page config or None
    """
    result = db.search(LandingPage.slug == slug)
    return result[0] if result else None


def get_all_landing_pages():
    """
    Retrieve all landing pages.

    Returns:
        list: All landing page configurations
    """
    return db.all()


def update_landing_page(slug, updates):
    """
    Update landing page configuration.

    Args:
        slug (str): URL slug
        updates (dict): Fields to update

    Returns:
        bool: Success status
    """
    try:
        updates['updated_at'] = datetime.now().isoformat()
        db.update(updates, LandingPage.slug == slug)
        return True
    except Exception as e:
        print(f"Error updating landing page: {e}")
        return False


def delete_landing_page(slug):
    """
    Delete a landing page.

    Args:
        slug (str): URL slug

    Returns:
        bool: Success status
    """
    try:
        db.remove(LandingPage.slug == slug)
        return True
    except Exception as e:
        print(f"Error deleting landing page: {e}")
        return False


def toggle_landing_page(slug, enabled=None):
    """
    Toggle or set enabled status of a landing page.

    Args:
        slug (str): URL slug
        enabled (bool, optional): If provided, sets status. Otherwise toggles.

    Returns:
        bool: New enabled status
    """
    page = get_landing_page_by_slug(slug)
    if page:
        if enabled is None:
            enabled = not page.get('enabled', True)
        update_landing_page(slug, {'enabled': enabled})
        return enabled
    return False


def clone_landing_page(source_slug, new_slug, variant_name=''):
    """
    Clone an existing landing page with a new slug.

    Args:
        source_slug (str): Slug of page to clone
        new_slug (str): New slug for cloned page
        variant_name (str): Name for the variant

    Returns:
        dict: Cloned landing page or None
    """
    source = get_landing_page_by_slug(source_slug)
    if not source:
        return None

    # Check if new slug already exists
    if db.search(LandingPage.slug == new_slug):
        return None

    # Create new config from source
    config = {k: v for k, v in source.items() if k not in ['id', 'slug', 'created_at', 'updated_at']}
    config['variant_name'] = variant_name or f"Clone of {source_slug}"
    config['notes'] = f"Cloned from {source_slug} on {datetime.now().strftime('%Y-%m-%d')}"

    return create_landing_page(new_slug, source['base_template'], config)


def get_landing_pages_by_template(base_template):
    """
    Get all landing pages using a specific base template.

    Args:
        base_template (str): Base template key

    Returns:
        list: Landing pages using this template
    """
    return db.search(LandingPage.base_template == base_template)


def search_landing_pages(query_text):
    """
    Search landing pages by slug, title, or notes.

    Args:
        query_text (str): Search query

    Returns:
        list: Matching landing pages
    """
    query_lower = query_text.lower()

    def matches(page):
        return (
            query_lower in page.get('slug', '').lower() or
            query_lower in page.get('page_title', '').lower() or
            query_lower in page.get('variant_name', '').lower() or
            query_lower in page.get('notes', '').lower()
        )

    return [page for page in db.all() if matches(page)]
