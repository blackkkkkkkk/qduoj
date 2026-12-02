import os
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils.timezone import now

from class_group.models import ClassPackageSubmission


class Command(BaseCommand):
    help = "删除 7 天前的比赛压缩包文件（保留提交记录）"

    def handle(self, *args, **options):
        cutoff = now() - timedelta(days=7)
        queryset = ClassPackageSubmission.objects.filter(
            create_time__lt=cutoff).exclude(file_path="")
        cleared = 0
        for record in queryset:
            if record.file_path and os.path.isfile(record.file_path):
                try:
                    os.remove(record.file_path)
                except OSError:
                    pass
            record.file_path = ""
            record.save(update_fields=["file_path"])
            cleared += 1
        self.stdout.write("cleaned %d expired package files" % cleared)
