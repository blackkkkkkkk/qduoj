from django.db import migrations
import utils.models


class Migration(migrations.Migration):

    dependencies = [
        ('class_group', '0024_article_public_reject_reason'),
    ]

    operations = [
        migrations.AlterField(
            model_name='article',
            name='content',
            field=utils.models.MarkdownRichTextField(),
        ),
    ]
