# Hero Content Management with TinyDB

This project uses TinyDB to manage hero section content for the Business Plans and Marketing Plans pages. This allows you to easily update hero messaging without modifying code.

## Overview

Hero content is stored in a JSON database (`data/hero_content.json`) and can be managed in three ways:
1. **Web Interface** - Edit content through a user-friendly admin page
2. **Command Line** - Use Django management commands
3. **Direct API** - Use Python functions in your code

## Database Structure

The TinyDB database stores two hero types:

### Business Hero
- `subtitle` - Small text above title
- `title` - Main heading
- `paragraph` - Description text
- `cta_text` - Primary call-to-action button text
- `cta_url` - Primary CTA URL
- `secondary_cta_text` - Secondary button text
- `secondary_cta_url` - Secondary button URL
- `enabled` - Show/hide hero (boolean)

### Marketing Hero
- `subtitle` - Small text above title
- `title` - Main heading
- `paragraph` - Description text
- `cta_text` - Call-to-action button text
- `cta_url` - CTA URL
- `satisfaction_text` - Satisfaction percentage text (e.g., "98% - User Satisfaction")
- `trust_text` - Trust indicator text (e.g., "Trusted by 100,000+ Businesses")
- `enabled` - Show/hide hero (boolean)

## Method 1: Web Interface (Recommended)

### Accessing the Admin Page

Navigate to: `http://yourdomain.com/admin/hero-content/`

### Features

- **Visual Editor**: Edit all hero content fields in a user-friendly form
- **Separate Forms**: Business and Marketing heroes have dedicated sections
- **Enable/Disable**: Toggle heroes on/off without deleting content
- **Live Preview**: Changes appear immediately on your site
- **Success Messages**: Confirmation when content is saved

### Usage

1. Go to `/admin/hero-content/`
2. Scroll to the hero you want to edit (Business or Marketing)
3. Update the fields as needed
4. Click "Save Business Hero" or "Save Marketing Hero"
5. Check the website to see your changes

## Method 2: Command Line Interface

### Available Commands

```bash
# List all hero content
python manage.py edit_hero list

# View specific hero details
python manage.py edit_hero view --type business
python manage.py edit_hero view --type marketing

# Edit hero content
python manage.py edit_hero edit --type business --title "New Title"
python manage.py edit_hero edit --type marketing --subtitle "Powered by AI"

# Toggle hero on/off
python manage.py edit_hero toggle --type business
python manage.py edit_hero toggle --type marketing --enabled True
```

### Edit Command Examples

```bash
# Update business hero title and subtitle
python manage.py edit_hero edit --type business \
  --title "Revolutionary Business Planning" \
  --subtitle "AI-Powered Solutions"

# Update marketing hero CTA
python manage.py edit_hero edit --type marketing \
  --cta-text "Start Free Trial" \
  --cta-url "https://app.example.com/signup"

# Update satisfaction text
python manage.py edit_hero edit --type marketing \
  --satisfaction-text "<span>99%</span> - Customer Satisfaction"

# Disable a hero
python manage.py edit_hero toggle --type business --enabled False
```

### All Available Flags

- `--subtitle` - Hero subtitle
- `--title` - Hero title
- `--paragraph` - Hero paragraph/description
- `--cta-text` - CTA button text
- `--cta-url` - CTA button URL
- `--secondary-cta-text` - Secondary CTA text (business only)
- `--secondary-cta-url` - Secondary CTA URL (business only)
- `--satisfaction-text` - Satisfaction text (marketing only)
- `--trust-text` - Trust/social proof text (marketing only)
- `--enabled` - Enable/disable hero

## Method 3: Python API

### Import Functions

```python
from pages.hero_content import (
    get_hero_content,
    update_hero_content,
    get_all_hero_content,
    toggle_hero_enabled
)
```

### Retrieve Content

```python
# Get business hero content
business_hero = get_hero_content('business')
print(business_hero['title'])

# Get marketing hero content
marketing_hero = get_hero_content('marketing')
print(marketing_hero['subtitle'])

# Get all heroes
all_heroes = get_all_hero_content()
```

### Update Content

```python
# Update business hero
update_hero_content('business', {
    'title': 'New Business Title',
    'subtitle': 'Updated Subtitle',
    'cta_text': 'Get Started Now'
})

# Update marketing hero
update_hero_content('marketing', {
    'paragraph': 'New description text',
    'satisfaction_text': '<span>99%</span> - User Satisfaction'
})
```

### Toggle Enabled Status

```python
# Toggle business hero
new_status = toggle_hero_enabled('business')
print(f"Business hero is now: {'enabled' if new_status else 'disabled'}")

# Explicitly set status
toggle_hero_enabled('marketing', enabled=True)  # Enable
toggle_hero_enabled('marketing', enabled=False) # Disable
```

## Template Usage

Heroes automatically use TinyDB content when available, with fallback to default values:

### Business Hero Template
```django
{% include 'partials/business-hero-partial.html' %}
```

The template receives `hero` context variable from the `business_plans` view.

### Marketing Hero Template
```django
{% include 'partials/marketing-hero-partial.html' %}
```

The template receives `hero` context variable from the `marketing_plans` view.

## File Locations

```
ventureplanner3/
├── data/
│   └── hero_content.json          # TinyDB database (auto-created)
├── pages/
│   ├── hero_content.py            # Core TinyDB functions
│   ├── views.py                   # Views (includes hero_admin)
│   ├── urls.py                    # URL routing
│   └── management/
│       └── commands/
│           └── edit_hero.py       # CLI management command
└── templates/
    ├── pages/
    │   └── hero-admin.html        # Web admin interface
    └── partials/
        ├── business-hero-partial.html
        └── marketing-hero-partial.html
```

## Default Content

On first run, the system automatically initializes with default content:

**Business Hero:**
- Subtitle: "AI-Powered Business Planning"
- Title: "A Step-by-Step Business Plan, Built One Question at a Time."
- Paragraph: "Venture Planner is the world's most advanced business planning platform..."
- CTA: "Get Started Free" → `https://app.ventureplanner.ai/business_register`
- Secondary CTA: "Marketing Plans" → `/marketing-plans/`

**Marketing Hero:**
- Subtitle: "Powered by AI"
- Title: "Professional Marketing Planning - Become Unstoppable"
- Paragraph: "Generate exhaustive, multi-channel marketing strategies..."
- CTA: "Get Started Free" → `/contact/`
- Satisfaction: "98% - User Satisfaction"
- Trust: "Trusted by 100,000+ Businesses. As Seen on:"

## Troubleshooting

### Database Not Found
If `data/hero_content.json` doesn't exist, it will be auto-created when you:
- Visit the admin page
- Run any management command
- Call any Python API function

### Content Not Showing
1. Check if hero is enabled: `python manage.py edit_hero view --type business`
2. Verify template is included in page template
3. Check that view passes `hero` context to template
4. Clear browser cache and refresh

### Reset to Defaults
Delete the database file and it will recreate with defaults:
```bash
rm data/hero_content.json
python manage.py edit_hero list  # This will recreate it
```

## Best Practices

1. **Use the Web Interface** for most edits - it's the easiest
2. **Test Changes** on a staging environment first
3. **Keep Backups** of your `data/hero_content.json` file
4. **Use HTML Entities** carefully in text fields (e.g., `&amp;` not `&`)
5. **Keep CTAs Clear** - Short, action-oriented button text works best
6. **Monitor Analytics** after changing hero messaging

## Tips for Effective Hero Content

### Titles
- Keep under 60 characters
- Use power words (Revolutionary, Transform, Unlock)
- Focus on benefits, not features

### Paragraphs
- 1-2 sentences maximum
- Address a pain point
- Promise a solution

### CTAs
- Use action verbs (Start, Get, Try, Build)
- Create urgency when appropriate
- Make the value clear

### A/B Testing
Save your database file before testing new messaging:
```bash
cp data/hero_content.json data/hero_content.backup.json
```

Test different versions and measure:
- Click-through rates on CTAs
- Time on page
- Bounce rate
- Conversion rate

Restore backup if needed:
```bash
cp data/hero_content.backup.json data/hero_content.json
```

## Support

For issues or questions:
1. Check this documentation
2. Review the code in `pages/hero_content.py`
3. Contact the development team
