# Generated manually for student note public-request workflow

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('class_group', '0021_classexercisemessage_parent'),
    ]

    operations = [
        migrations.AddField(
            model_name='article',
            name='public_request_status',
            field=models.CharField(default='', max_length=16),
        ),
        migrations.AddField(
            model_name='article',
            name='public_request_time',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='article',
            name='public_review_time',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
