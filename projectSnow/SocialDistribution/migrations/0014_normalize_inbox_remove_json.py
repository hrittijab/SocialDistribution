from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('SocialDistribution', '0013_remotenode_inbox_source_node'),
    ]

    operations = [
        # Add new normalized foreign key fields
        migrations.AddField(
            model_name='inbox',
            name='related_post',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='inbox_notifications', to='SocialDistribution.post'),
        ),
        migrations.AddField(
            model_name='inbox',
            name='related_comment',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='inbox_notifications', to='SocialDistribution.comment'),
        ),
        migrations.AddField(
            model_name='inbox',
            name='related_like',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='inbox_notifications', to='SocialDistribution.like'),
        ),
        migrations.AddField(
            model_name='inbox',
            name='related_follow',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='inbox_notifications', to='SocialDistribution.following'),
        ),
        # Remove the old JSONField data column
        migrations.RemoveField(
            model_name='inbox',
            name='data',
        ),
    ]

