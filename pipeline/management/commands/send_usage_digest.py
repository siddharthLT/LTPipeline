from django.core.management.base import BaseCommand

from pipeline.usage_digest_email import gather, render, send_usage_digest


class Command(BaseCommand):
    help = 'Send the usage digest email to the addresses given with --to, or write it to a file with --preview.'

    def add_arguments(self, parser):
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument('--to', nargs='+', help='Send to these addresses')
        group.add_argument('--preview', help='Write the HTML to this file and send nothing')
        parser.add_argument('--test', action='store_true', help='Mark the subject as a test')

    def handle(self, *args, **opts):
        if opts['preview']:
            subject, html, _ = render(gather())
            with open(opts['preview'], 'w') as f:
                f.write(html)
            self.stdout.write('%s\n%d KB -> %s' % (subject, len(html.encode()) // 1024, opts['preview']))
            return
        for email, result in send_usage_digest(opts['to'], subject_prefix='[Test] ' if opts['test'] else ''):
            self.stdout.write('%s: %s' % (email, result))
