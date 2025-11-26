# pages/hero_content.py

import os
from tinydb import TinyDB, Query
from django.conf import settings

# Define the path for the TinyDB database
DB_PATH = os.path.join(settings.BASE_DIR, 'data', 'hero_content.json')

# Ensure the data directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Initialize TinyDB
db = TinyDB(DB_PATH)
Hero = Query()


def get_default_hero_data():
    """Returns default hero content structure."""
    return {
        'business': {
            'subtitle': 'AI-Powered Business Planning',
            'title': 'A Step-by-Step Business Plan, Built One Question at a Time.',
            'paragraph': "Venture Planner is the world's most advanced business planning platform. Move beyond generic, fill-in-the-blank templates and co-create a bespoke, data-driven strategy that is as unique as your business.",
            'cta_text': 'Get Started Free',
            'cta_url': 'https://app.ventureplanner.ai/business_register',
            'secondary_cta_text': 'Marketing Plans',
            'secondary_cta_url': '/marketing-plans/',
            'enabled': True
        },
        'marketing': {
            'subtitle': 'Powered by AI',
            'title': 'Professional Marketing Planning - Become Unstoppable',
            'paragraph': 'Generate exhaustive, multi-channel marketing strategies for digital marketing, direct response marketing, traditional advertising, SEO, public relations, and much, much more.',
            'cta_text': 'Get Started Free',
            'cta_url': '/contact/',
            'satisfaction_text': '98% - User Satisfaction',
            'trust_text': 'Trusted by 100,000+ Businesses. As Seen on:',
            'enabled': True
        }
    }


def initialize_db():
    """Initialize the database with default content if empty."""
    if len(db) == 0:
        default_data = get_default_hero_data()
        for hero_type, content in default_data.items():
            db.insert({
                'type': hero_type,
                **content
            })
        print(f"✓ Initialized hero content database at {DB_PATH}")
    return db


def get_hero_content(hero_type):
    """
    Retrieve hero content by type.

    Args:
        hero_type (str): Type of hero ('business' or 'marketing')

    Returns:
        dict: Hero content dictionary
    """
    result = db.search(Hero.type == hero_type)
    if result:
        return result[0]

    # If not found, return default and save it
    default_data = get_default_hero_data()
    if hero_type in default_data:
        content = {'type': hero_type, **default_data[hero_type]}
        db.insert(content)
        return content

    return None


def update_hero_content(hero_type, content_dict):
    """
    Update hero content for a specific type.

    Args:
        hero_type (str): Type of hero ('business' or 'marketing')
        content_dict (dict): Dictionary with content fields to update

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        content_dict['type'] = hero_type
        if db.search(Hero.type == hero_type):
            db.update(content_dict, Hero.type == hero_type)
        else:
            db.insert(content_dict)
        return True
    except Exception as e:
        print(f"Error updating hero content: {e}")
        return False


def get_all_hero_content():
    """
    Retrieve all hero content.

    Returns:
        dict: Dictionary with hero types as keys
    """
    all_content = {}
    for hero_type in ['business', 'marketing']:
        content = get_hero_content(hero_type)
        if content:
            all_content[hero_type] = content
    return all_content


def toggle_hero_enabled(hero_type, enabled=None):
    """
    Toggle or set the enabled status of a hero.

    Args:
        hero_type (str): Type of hero
        enabled (bool, optional): If provided, sets the status. Otherwise toggles.

    Returns:
        bool: New enabled status
    """
    hero = get_hero_content(hero_type)
    if hero:
        if enabled is None:
            enabled = not hero.get('enabled', True)
        db.update({'enabled': enabled}, Hero.type == hero_type)
        return enabled
    return False


# Initialize the database on import
initialize_db()
