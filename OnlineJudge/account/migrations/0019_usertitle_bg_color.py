from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('account', '0018_user_notification'),
    ]

    operations = [
        migrations.AddField(
            model_name='usertitle',
            name='bg_color',
            field=models.CharField(default='#101c2e', max_length=16),
        ),
    ]
