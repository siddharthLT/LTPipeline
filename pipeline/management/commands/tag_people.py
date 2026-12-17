from django.core.management.base import BaseCommand

from pipeline import people_tags


class Command(BaseCommand):
    help = 'Tag the people of accounts above 10% that have no tags yet (same job as the daily cron). --dry-run lists what is pending.'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true')
        parser.add_argument('--no-email', action='store_true')

    def handle(self, *a, **o):
        if o['dry_run']:
            for acct, rows in people_tags.pending():
                self.stdout.write('%s (%d%%): %d people' % (acct.name, acct.score, len(rows)))
            return
        self.stdout.write(str(people_tags.run(deadline=3600, notify=not o['no_email'])))
