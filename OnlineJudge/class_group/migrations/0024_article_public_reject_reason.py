from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('class_group', '0023_article_tags'),
    ]

    operations = [
        migrations.AddField(
            model_name='article',
            name='public_reject_reason',
            field=models.TextField(blank=True, default=''),
        ),
    ]
