from django.core.management.base import BaseCommand
from sync.sync_worker import push_unsynced_data

class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        push_unsynced_data()
        self.stdout.write("Sync attempted")