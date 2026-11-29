from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = ("Create (or update) a customer login for the sharepoint deployment. It has no password, signs in with the emailed code, "
            "and can only open its own portal, e.g.: create_portal_user someone@customer.com --portal stevanato --name 'Some One'")

    def add_arguments(self, parser):
        parser.add_argument('email')
        parser.add_argument('--portal', required=True, help="the portal this person may open, e.g. 'stevanato'")
        parser.add_argument('--name', default='')

    def handle(self, email, portal, name, **opts):
        email = email.strip().lower()
        user = User.objects.filter(email=email).first()
        if user and not user.portal:
            raise CommandError('%s is a Lunartree team login; refusing to turn it into a customer login.' % email)
        if user:
            user.portal, user.is_active = portal, True
            if name:
                user.name = name
            user.save()
            self.stdout.write('Updated %s (portal %s)' % (email, portal))
        else:
            user = User.objects.create_user(email, None, name=name, portal=portal)  # no password: the emailed code is the only way in
            self.stdout.write('Created %s (portal %s)' % (email, portal))
