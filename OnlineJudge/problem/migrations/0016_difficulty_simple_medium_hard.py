from django.db import migrations

DIFFICULTY_MAP = {
    "Low": "简单", "入门": "简单", "普及-": "简单", "普及": "简单", "普及+": "简单",
    "Mid": "中等", "提高": "中等", "提高+": "中等", "省选-": "中等", "省选": "中等",
    "High": "困难", "NOI-": "困难", "NOI": "困难", "NOI+": "困难",
}


def map_difficulty(apps, schema_editor):
    Problem = apps.get_model("problem", "Problem")
    for old, new in DIFFICULTY_MAP.items():
        Problem.objects.filter(difficulty=old).update(difficulty=new)


class Migration(migrations.Migration):

    dependencies = [
        ("problem", "0015_auto_20261201_0416"),
    ]

    operations = [
        migrations.RunPython(map_difficulty, migrations.RunPython.noop),
    ]
