from django.db import migrations
from django.db.models import JSONField


def init_existing_tags(apps, schema_editor):
    Article = apps.get_model('class_group', 'Article')
    articles = list(Article.objects.all())
    for article in articles:
        article.tags = [article.category] if article.category else ['公告']
    if articles:
        Article.objects.bulk_update(articles, ['tags'])


class Migration(migrations.Migration):

    dependencies = [
        ('class_group', '0022_article_public_request'),
    ]

    operations = [
        migrations.AddField(
            model_name='article',
            name='tags',
            field=JSONField(default=list),
        ),
        migrations.RunPython(init_existing_tags, migrations.RunPython.noop),
    ]
