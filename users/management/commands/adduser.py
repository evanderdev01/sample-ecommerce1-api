from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.models import Q


class Command(BaseCommand):
    help = 'Adds a API user'

    def add_arguments(self, parser):
        parser.add_argument('email', type=str, help='The email of the test user')
        parser.add_argument('mallid', type=str, help='The shopping mall id of the test user')
        parser.add_argument('password', type=str, help='The password for the test user')

    def handle(self, *args, **options):
        user = get_user_model()
        email = options['email']
        mallid = options['mallid']
        password = options['password']

        if user.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'User email: "{email}" already exists.'))
        elif user.objects.filter(email=email, mallid=mallid).exists():
            self.stdout.write(self.style.WARNING(f'User mallid: "{mallid}" already exists.'))
        elif user.objects.filter(Q(mallid=email)|Q(email=mallid)).exists():
            # Identity by mallid or email so they have to be different in db
            self.stdout.write(self.style.WARNING(f'Registered user information is invalid.'))
        else:
            user.objects.create_user(email=email, mallid=mallid, password=password, is_staff=1)
            self.stdout.write(self.style.SUCCESS(f'Successfully added API user: {email}, mallid: {mallid}'))

