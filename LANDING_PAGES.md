# Dynamic Landing Pages System

Create unlimited landing page variants for A/B testing, SEO campaigns, and targeted messaging—all managed through TinyDB (JSON file) with zero database migrations.

## 🎯 Use Cases

1. **SEO Landing Pages** - Target specific keywords with custom messaging
2. **A/B Testing** - Test different hero content and CTAs
3. **Industry-Specific Pages** - Customize messaging for different verticals
4. **Campaign Pages** - Create unique pages for marketing campaigns
5. **Geographic Variants** - Different messaging for different regions
6. **Partner Pages** - Custom pages for affiliate/partner traffic

## 🚀 Quick Start

### Create Your First Landing Page (Web Interface)

1. Visit `http://localhost:8080/manage/landing-pages/`
2. Fill in the form:
   - **Slug**: `business-plans-saas` (becomes `/business-plans-saas/`)
   - **Base Template**: Choose `Business Plans Page`
   - **Hero Title**: "SaaS Business Plans That Get Funded"
   - **Hero Paragraph**: "Custom messaging for SaaS startups..."
3. Click "Create Landing Page"
4. Visit `http://localhost:8080/business-plans-saas/`

### Create Using CLI

```bash
python manage.py manage_landing_pages create \
  --slug business-plans-tech \
  --base-template business-plans \
  --hero-title "Tech Startup Business Plans" \
  --hero-subtitle "Silicon Valley Ready" \
  --variant-name "Tech Vertical Test"
```

## 📋 Features

### Content Override System

Each landing page can override:
- **Hero Content**: Title, subtitle, paragraph, CTA text/URL
- **SEO**: Page title, meta description, meta keywords
- **Tracking**: Analytics ID, variant name for split testing
- **Notes**: Internal notes about the page/campaign

### Base Templates

Choose from these base templates:
- `business-plans` - Business planning page layout
- `marketing-plans` - Marketing planning page layout
- `home` - Homepage layout

The landing page inherits the layout and sections, but overrides specific content.

### Clone Function

Quickly create variants by cloning existing pages:
```bash
python manage.py manage_landing_pages clone \
  --slug business-plans-saas \
  --new-slug business-plans-saas-variant-b \
  --variant-name "Variant B - Different CTA"
```

Then edit the cloned page to test different messaging.

## 🔧 Management

### Web Interface

**Access**: `http://localhost:8080/manage/landing-pages/`

Features:
- ✅ Create new landing pages
- ✅ View all pages in table format
- ✅ Clone pages for A/B testing
- ✅ Delete pages
- ✅ Enable/disable pages
- ✅ Direct links to view live pages

### CLI Commands

```bash
# List all landing pages
python manage.py manage_landing_pages list

# View available base templates
python manage.py manage_landing_pages templates

# View specific page details
python manage.py manage_landing_pages view --slug business-plans-saas

# Create new page
python manage.py manage_landing_pages create \
  --slug my-landing-page \
  --base-template business-plans \
  --hero-title "My Custom Title" \
  --page-title "SEO Title" \
  --meta-description "SEO description"

# Edit existing page
python manage.py manage_landing_pages edit \
  --slug business-plans-saas \
  --hero-title "Updated Title" \
  --analytics-id "variant-a"

# Clone page
python manage.py manage_landing_pages clone \
  --slug business-plans-saas \
  --new-slug business-plans-saas-v2 \
  --variant-name "Version 2"

# Toggle page on/off
python manage.py manage_landing_pages toggle --slug business-plans-saas

# Delete page
python manage.py manage_landing_pages delete --slug old-page

# Search pages
python manage.py manage_landing_pages search --search "saas"
```

## 📊 A/B Testing Example

### Scenario: Test Two Different CTAs

**Step 1: Create Variant A**
```bash
python manage.py manage_landing_pages create \
  --slug business-plans-startup-a \
  --base-template business-plans \
  --hero-title "Build Your Startup's Future" \
  --hero-cta-text "Start Free Trial" \
  --analytics-id "cta-test-variant-a" \
  --variant-name "CTA Test - Variant A"
```

**Step 2: Clone to Variant B**
```bash
python manage.py manage_landing_pages clone \
  --slug business-plans-startup-a \
  --new-slug business-plans-startup-b \
  --variant-name "CTA Test - Variant B"
```

**Step 3: Edit Variant B**
```bash
python manage.py manage_landing_pages edit \
  --slug business-plans-startup-b \
  --hero-cta-text "Get Started Now" \
  --analytics-id "cta-test-variant-b"
```

**Step 4: Split Traffic**
- Send 50% of traffic to `/business-plans-startup-a/`
- Send 50% of traffic to `/business-plans-startup-b/`
- Track conversions by `analytics_id` in your analytics platform

**Step 5: Analyze & Apply Winner**
```bash
# Disable losing variant
python manage.py manage_landing_pages toggle --slug business-plans-startup-b --enabled False
```

## 🎨 SEO Campaign Example

### Create Industry-Specific Landing Pages

```bash
# Real Estate
python manage.py manage_landing_pages create \
  --slug business-plans-real-estate \
  --base-template business-plans \
  --hero-title "Real Estate Business Plans" \
  --hero-paragraph "Plans for property development, agencies, and investors" \
  --page-title "Real Estate Business Plans | Venture Planner" \
  --meta-description "Professional business plans for real estate ventures" \
  --meta-keywords "real estate business plan, property development plan"

# Healthcare
python manage.py manage_landing_pages create \
  --slug business-plans-healthcare \
  --base-template business-plans \
  --hero-title "Healthcare & Medical Business Plans" \
  --hero-paragraph "HIPAA-compliant plans for medical practices and startups" \
  --page-title "Healthcare Business Plans | Venture Planner" \
  --meta-description "Business planning for healthcare and medical practices"

# E-commerce
python manage.py manage_landing_pages create \
  --slug business-plans-ecommerce \
  --base-template business-plans \
  --hero-title "E-commerce Business Plans" \
  --hero-paragraph "Strategic plans for online stores and marketplaces" \
  --page-title "E-commerce Business Plans | Venture Planner"
```

Now you have dedicated landing pages ranking for industry-specific keywords!

## 🔒 Data Storage

Landing pages are stored in: `data/landing_pages.json`

Example structure:
```json
{
  "_default": {
    "1": {
      "slug": "business-plans-saas",
      "base_template": "business-plans",
      "enabled": true,
      "page_title": "SaaS Business Plans",
      "hero_title": "Business Plans for SaaS Startups",
      "hero_paragraph": "Get funded with a data-driven SaaS business plan",
      "hero_cta_text": "Start Building",
      "analytics_id": "saas-variant-a",
      "variant_name": "SaaS Landing - Variant A",
      "created_at": "2025-01-15T10:30:00",
      "updated_at": "2025-01-15T14:20:00"
    }
  }
}
```

## 🛠️ Python API

```python
from pages.landing_pages import (
    create_landing_page,
    get_landing_page_by_slug,
    update_landing_page,
    clone_landing_page
)

# Create
page = create_landing_page('my-page', 'business-plans', {
    'hero_title': 'Custom Title',
    'enabled': True
})

# Get
page = get_landing_page_by_slug('my-page')
print(page['hero_title'])

# Update
update_landing_page('my-page', {
    'hero_title': 'Updated Title'
})

# Clone
cloned = clone_landing_page('my-page', 'my-page-v2', 'Version 2')
```

## 📈 Analytics Integration

Track page performance by including the `analytics_id` in your tracking code:

### Google Analytics (in template)
```html
{% if landing_page %}
<script>
  gtag('event', 'page_view', {
    'variant': '{{ landing_page.analytics_id }}',
    'landing_page': '{{ landing_page.slug }}'
  });
</script>
{% endif %}
```

### In Your View Layer
```python
context['landing_page']  # Contains all page metadata
context['landing_page']['analytics_id']  # e.g., "variant-a"
context['landing_page']['variant_name']  # e.g., "CTA Test Variant A"
```

## ⚠️ Important Notes

### URL Priority

The dynamic landing page route is defined LAST in `urls.py`:
```python
path('<slug:slug>/', views.dynamic_landing_page, name='dynamic_landing_page'),
```

This means:
- ✅ `/about/` - Still goes to existing about page
- ✅ `/contact/` - Still goes to existing contact page
- ✅ `/business-plans-saas/` - Goes to dynamic landing page (if exists)
- ✅ `/random-url/` - 404 if no landing page exists with that slug

### Avoid Conflicts

Don't create landing pages with slugs that conflict with existing routes:
- ❌ `about`
- ❌ `contact`
- ❌ `blog`
- ❌ `plans`
- ✅ `business-plans-saas` (custom variant)
- ✅ `marketing-for-tech`
- ✅ `startup-business-plans`

### Performance

- TinyDB is fast for small datasets (100s of pages)
- All pages loaded in memory on first access
- No database queries needed
- JSON file is ~1-2KB per page

## 🎓 Best Practices

### 1. Naming Convention

Use descriptive slugs:
- `business-plans-[industry]` (e.g., `business-plans-saas`)
- `[page-type]-[keyword]-[variant]` (e.g., `marketing-plans-tech-v2`)

### 2. Variant Tracking

Always set `variant_name` and `analytics_id`:
```bash
--variant-name "Homepage Hero Test - Variant A"
--analytics-id "hero-test-a"
```

### 3. Documentation

Use the `notes` field:
```bash
--notes "Campaign: Q1 2025 SaaS Push. Target: Tech startups. CPC: $2.50"
```

### 4. Testing

Test pages before sending traffic:
1. Create page
2. Visit URL manually
3. Check all content renders correctly
4. Enable page
5. Send traffic

### 5. Archiving

Disable instead of delete:
```bash
python manage.py manage_landing_pages toggle --slug old-campaign --enabled False
```

You can always re-enable later!

## 🔍 Troubleshooting

### Page Shows 404

1. Check page exists: `python manage.py manage_landing_pages list`
2. Check page is enabled: `python manage.py manage_landing_pages view --slug your-slug`
3. Check slug doesn't conflict with existing routes
4. Try different slug

### Content Not Showing

1. Check base template is correct
2. Verify overrides are set: `python manage.py manage_landing_pages view --slug your-slug`
3. Clear browser cache
4. Check template has `{% if hero %}` conditionals

### Can't Access Admin Page

Visit: `http://localhost:8080/manage/landing-pages/`

(No login required unless you add authentication)

## 📚 Advanced: Custom Templates

To add new base templates, edit `pages/landing_pages.py`:

```python
def get_available_base_templates():
    return [
        # ... existing templates ...
        {
            'key': 'custom-page',
            'name': 'Custom Page Layout',
            'description': 'Your custom template',
            'view': 'custom_view'
        }
    ]
```

Then handle it in `pages/views.py` dynamic_landing_page function.

## 🚀 Go Build!

You now have a powerful landing page system that requires:
- ✅ No database migrations
- ✅ No code changes for new pages
- ✅ Simple JSON file storage
- ✅ Web UI and CLI management
- ✅ Perfect for SEO and A/B testing

Start creating your first landing page and watch your conversions improve!
