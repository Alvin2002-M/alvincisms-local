from django.db.models.signals import post_save
from django.dispatch import receiver
from students.models import LevelSubject,ClassSubject




@receiver(post_save, sender="teachers.Class")
def create_class_subjects(sender, instance, created, **kwargs):
      if created:
         level_subjects = LevelSubject.objects.filter(level=instance.level)

         ClassSubject.objects.bulk_create([
         ClassSubject(grade=instance, subject=ls.subject)
            for ls in level_subjects
        ])
 
