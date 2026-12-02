from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('class_group', '0010_classpackagesubmission_file_path'),
    ]

    operations = [
        migrations.AddField(
            model_name='classpaper',
            name='duration',
            field=models.IntegerField(default=0),
        ),
    ]