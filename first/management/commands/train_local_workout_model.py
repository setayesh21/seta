import json

from django.core.management.base import BaseCommand, CommandError
from first.smart_engine.training import train
from first.models import WorkoutEngineSettings


class Command(BaseCommand):
    help = 'Train the small offline workout model from public exercise features and synthetic policy labels.'

    def add_arguments(self, parser):
        parser.add_argument('--profiles', type=int, default=3000)
        parser.add_argument('--seed', type=int, default=42)

    def handle(self, *args, **options):
        if options['profiles'] < 100:
            raise CommandError('Use at least 100 synthetic profiles for a grouped evaluation.')
        try:
            report = train(options['profiles'], options['seed'], WorkoutEngineSettings.current().policy)
        except ImportError as error:
            raise CommandError('Install requirements-training.txt in your Python environment.') from error
        self.stdout.write(json.dumps(report, indent=2))
