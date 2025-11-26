# pages/management/commands/edit_hero.py

from django.core.management.base import BaseCommand
from pages.hero_content import (
    get_hero_content,
    update_hero_content,
    get_all_hero_content,
    toggle_hero_enabled
)


class Command(BaseCommand):
    help = 'Manage hero content stored in TinyDB'

    def add_arguments(self, parser):
        parser.add_argument(
            'action',
            type=str,
            choices=['list', 'view', 'edit', 'toggle'],
            help='Action to perform: list, view, edit, or toggle'
        )
        parser.add_argument(
            '--type',
            type=str,
            choices=['business', 'marketing'],
            help='Hero type (business or marketing)'
        )
        parser.add_argument('--subtitle', type=str, help='Hero subtitle')
        parser.add_argument('--title', type=str, help='Hero title')
        parser.add_argument('--paragraph', type=str, help='Hero paragraph')
        parser.add_argument('--cta-text', type=str, help='CTA button text')
        parser.add_argument('--cta-url', type=str, help='CTA button URL')
        parser.add_argument('--secondary-cta-text', type=str, help='Secondary CTA text (business only)')
        parser.add_argument('--secondary-cta-url', type=str, help='Secondary CTA URL (business only)')
        parser.add_argument('--satisfaction-text', type=str, help='Satisfaction text (marketing only)')
        parser.add_argument('--trust-text', type=str, help='Trust text (marketing only)')
        parser.add_argument('--enabled', type=bool, help='Enable/disable hero')

    def handle(self, *args, **options):
        action = options['action']

        if action == 'list':
            self.list_all()
        elif action == 'view':
            if not options['type']:
                self.stderr.write(self.style.ERROR('--type is required for view action'))
                return
            self.view_hero(options['type'])
        elif action == 'edit':
            if not options['type']:
                self.stderr.write(self.style.ERROR('--type is required for edit action'))
                return
            self.edit_hero(options)
        elif action == 'toggle':
            if not options['type']:
                self.stderr.write(self.style.ERROR('--type is required for toggle action'))
                return
            self.toggle_hero(options['type'], options.get('enabled'))

    def list_all(self):
        """List all hero content."""
        self.stdout.write(self.style.SUCCESS('\n=== All Hero Content ===\n'))
        all_content = get_all_hero_content()

        for hero_type, content in all_content.items():
            enabled_status = '✓' if content.get('enabled', True) else '✗'
            self.stdout.write(self.style.SUCCESS(f"\n{enabled_status} {hero_type.upper()} HERO"))
            self.stdout.write(f"  Subtitle: {content.get('subtitle', 'N/A')}")
            self.stdout.write(f"  Title: {content.get('title', 'N/A')}")
            self.stdout.write(f"  CTA: {content.get('cta_text', 'N/A')} -> {content.get('cta_url', 'N/A')}")

    def view_hero(self, hero_type):
        """View detailed hero content."""
        content = get_hero_content(hero_type)
        if not content:
            self.stderr.write(self.style.ERROR(f'Hero type "{hero_type}" not found'))
            return

        self.stdout.write(self.style.SUCCESS(f'\n=== {hero_type.upper()} HERO ===\n'))
        for key, value in content.items():
            if key != 'type':
                self.stdout.write(f'{key}: {value}')

    def edit_hero(self, options):
        """Edit hero content."""
        hero_type = options['type']
        updates = {}

        # Map command line arguments to database fields
        field_mapping = {
            'subtitle': 'subtitle',
            'title': 'title',
            'paragraph': 'paragraph',
            'cta_text': 'cta_text',
            'cta_url': 'cta_url',
            'secondary_cta_text': 'secondary_cta_text',
            'secondary_cta_url': 'secondary_cta_url',
            'satisfaction_text': 'satisfaction_text',
            'trust_text': 'trust_text',
            'enabled': 'enabled'
        }

        for arg_key, db_key in field_mapping.items():
            value = options.get(arg_key.replace('_', '-'))
            if value is not None:
                updates[db_key] = value

        if not updates:
            self.stderr.write(self.style.ERROR('No fields to update. Use --help for available options.'))
            return

        if update_hero_content(hero_type, updates):
            self.stdout.write(self.style.SUCCESS(f'✓ Updated {hero_type} hero content'))
            self.view_hero(hero_type)
        else:
            self.stderr.write(self.style.ERROR(f'Failed to update {hero_type} hero content'))

    def toggle_hero(self, hero_type, enabled=None):
        """Toggle hero enabled status."""
        new_status = toggle_hero_enabled(hero_type, enabled)
        status_text = 'enabled' if new_status else 'disabled'
        self.stdout.write(self.style.SUCCESS(f'✓ {hero_type.upper()} hero is now {status_text}'))
