# pages/management/commands/manage_landing_pages.py

from django.core.management.base import BaseCommand
from pages.landing_pages import (
    create_landing_page,
    get_landing_page_by_slug,
    get_all_landing_pages,
    update_landing_page,
    delete_landing_page,
    toggle_landing_page,
    clone_landing_page,
    get_available_base_templates,
    search_landing_pages
)


class Command(BaseCommand):
    help = 'Manage dynamic landing pages stored in TinyDB'

    def add_arguments(self, parser):
        parser.add_argument(
            'action',
            type=str,
            choices=['list', 'view', 'create', 'edit', 'delete', 'toggle', 'clone', 'search', 'templates'],
            help='Action to perform'
        )
        parser.add_argument('--slug', type=str, help='Landing page slug')
        parser.add_argument('--base-template', type=str, help='Base template (business-plans, marketing-plans, home)')
        parser.add_argument('--new-slug', type=str, help='New slug (for clone)')
        parser.add_argument('--variant-name', type=str, help='Variant name for tracking')

        # SEO fields
        parser.add_argument('--page-title', type=str, help='Page title')
        parser.add_argument('--meta-description', type=str, help='Meta description')
        parser.add_argument('--meta-keywords', type=str, help='Meta keywords')

        # Hero overrides
        parser.add_argument('--hero-subtitle', type=str, help='Hero subtitle')
        parser.add_argument('--hero-title', type=str, help='Hero title')
        parser.add_argument('--hero-paragraph', type=str, help='Hero paragraph')
        parser.add_argument('--hero-cta-text', type=str, help='Hero CTA text')
        parser.add_argument('--hero-cta-url', type=str, help='Hero CTA URL')

        # Other fields
        parser.add_argument('--analytics-id', type=str, help='Analytics/variant ID')
        parser.add_argument('--notes', type=str, help='Notes about this page')
        parser.add_argument('--enabled', type=bool, help='Enable/disable page')
        parser.add_argument('--search', type=str, help='Search query')

    def handle(self, *args, **options):
        action = options['action']

        if action == 'list':
            self.list_all()
        elif action == 'templates':
            self.list_templates()
        elif action == 'view':
            if not options['slug']:
                self.stderr.write(self.style.ERROR('--slug is required'))
                return
            self.view_page(options['slug'])
        elif action == 'create':
            if not options['slug'] or not options['base_template']:
                self.stderr.write(self.style.ERROR('--slug and --base-template are required'))
                return
            self.create_page(options)
        elif action == 'edit':
            if not options['slug']:
                self.stderr.write(self.style.ERROR('--slug is required'))
                return
            self.edit_page(options)
        elif action == 'delete':
            if not options['slug']:
                self.stderr.write(self.style.ERROR('--slug is required'))
                return
            self.delete_page(options['slug'])
        elif action == 'toggle':
            if not options['slug']:
                self.stderr.write(self.style.ERROR('--slug is required'))
                return
            self.toggle_page(options['slug'], options.get('enabled'))
        elif action == 'clone':
            if not options['slug'] or not options['new_slug']:
                self.stderr.write(self.style.ERROR('--slug and --new-slug are required'))
                return
            self.clone_page(options['slug'], options['new_slug'], options.get('variant_name', ''))
        elif action == 'search':
            if not options['search']:
                self.stderr.write(self.style.ERROR('--search is required'))
                return
            self.search_pages(options['search'])

    def list_all(self):
        """List all landing pages."""
        self.stdout.write(self.style.SUCCESS('\n=== All Landing Pages ===\n'))
        pages = get_all_landing_pages()

        if not pages:
            self.stdout.write('No landing pages found.')
            return

        for page in pages:
            status = '✓' if page.get('enabled', True) else '✗'
            variant = f" [{page.get('variant_name', 'default')}]" if page.get('variant_name') else ''
            self.stdout.write(
                f"{status} /{page['slug']}/ {variant}\n"
                f"   Base: {page['base_template']} | Title: {page.get('page_title', 'N/A')}\n"
            )

    def list_templates(self):
        """List available base templates."""
        self.stdout.write(self.style.SUCCESS('\n=== Available Base Templates ===\n'))
        templates = get_available_base_templates()

        for template in templates:
            self.stdout.write(
                f"• {template['key']}\n"
                f"  {template['name']} - {template['description']}\n"
            )

    def view_page(self, slug):
        """View detailed landing page info."""
        page = get_landing_page_by_slug(slug)
        if not page:
            self.stderr.write(self.style.ERROR(f'Landing page "{slug}" not found'))
            return

        self.stdout.write(self.style.SUCCESS(f'\n=== Landing Page: /{slug}/ ===\n'))
        for key, value in page.items():
            if key != 'id':
                self.stdout.write(f'{key}: {value}')

    def create_page(self, options):
        """Create new landing page."""
        slug = options['slug']
        base_template = options['base_template']

        config = {
            'page_title': options.get('page_title', ''),
            'meta_description': options.get('meta_description', ''),
            'meta_keywords': options.get('meta_keywords', ''),
            'hero_subtitle': options.get('hero_subtitle', ''),
            'hero_title': options.get('hero_title', ''),
            'hero_paragraph': options.get('hero_paragraph', ''),
            'hero_cta_text': options.get('hero_cta_text', ''),
            'hero_cta_url': options.get('hero_cta_url', ''),
            'analytics_id': options.get('analytics_id', ''),
            'variant_name': options.get('variant_name', ''),
            'notes': options.get('notes', ''),
            'enabled': options.get('enabled', True),
        }

        # Remove None values
        config = {k: v for k, v in config.items() if v is not None}

        page = create_landing_page(slug, base_template, config)
        if page:
            self.stdout.write(self.style.SUCCESS(f'✓ Created landing page: /{slug}/'))
            self.stdout.write(f'Access at: http://localhost:8080/{slug}/')
        else:
            self.stderr.write(self.style.ERROR(f'Failed to create page. Slug "{slug}" may already exist.'))

    def edit_page(self, options):
        """Edit existing landing page."""
        slug = options['slug']

        updates = {}
        field_mapping = {
            'page_title': 'page_title',
            'meta_description': 'meta_description',
            'meta_keywords': 'meta_keywords',
            'hero_subtitle': 'hero_subtitle',
            'hero_title': 'hero_title',
            'hero_paragraph': 'hero_paragraph',
            'hero_cta_text': 'hero_cta_text',
            'hero_cta_url': 'hero_cta_url',
            'analytics_id': 'analytics_id',
            'variant_name': 'variant_name',
            'notes': 'notes',
            'enabled': 'enabled',
        }

        for arg_key, db_key in field_mapping.items():
            value = options.get(arg_key.replace('_', '-'))
            if value is not None:
                updates[db_key] = value

        if not updates:
            self.stderr.write(self.style.ERROR('No fields to update'))
            return

        if update_landing_page(slug, updates):
            self.stdout.write(self.style.SUCCESS(f'✓ Updated landing page: /{slug}/'))
            self.view_page(slug)
        else:
            self.stderr.write(self.style.ERROR(f'Failed to update page "{slug}"'))

    def delete_page(self, slug):
        """Delete landing page."""
        if delete_landing_page(slug):
            self.stdout.write(self.style.SUCCESS(f'✓ Deleted landing page: /{slug}/'))
        else:
            self.stderr.write(self.style.ERROR(f'Failed to delete page "{slug}"'))

    def toggle_page(self, slug, enabled=None):
        """Toggle page enabled status."""
        new_status = toggle_landing_page(slug, enabled)
        status_text = 'enabled' if new_status else 'disabled'
        self.stdout.write(self.style.SUCCESS(f'✓ Page /{slug}/ is now {status_text}'))

    def clone_page(self, source_slug, new_slug, variant_name):
        """Clone existing page."""
        page = clone_landing_page(source_slug, new_slug, variant_name)
        if page:
            self.stdout.write(self.style.SUCCESS(f'✓ Cloned /{source_slug}/ to /{new_slug}/'))
            self.stdout.write(f'Access at: http://localhost:8080/{new_slug}/')
        else:
            self.stderr.write(self.style.ERROR(f'Failed to clone. Check that source exists and new slug is available.'))

    def search_pages(self, query):
        """Search landing pages."""
        results = search_landing_pages(query)
        self.stdout.write(self.style.SUCCESS(f'\n=== Search Results for "{query}" ===\n'))

        if not results:
            self.stdout.write('No matching pages found.')
            return

        for page in results:
            status = '✓' if page.get('enabled', True) else '✗'
            self.stdout.write(f"{status} /{page['slug']}/ - {page.get('page_title', 'N/A')}")
