from django.db import migrations, models
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('SocialDistribution', '0012_alter_post_content_type'),
    ]

    operations = [
        migrations.CreateModel(
            name='RemoteNode',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('display_name', models.CharField(blank=True, max_length=255)),
                ('base_url', models.URLField(unique=True)),
                ('username', models.CharField(max_length=255, unique=True)),
                ('password', models.CharField(max_length=255)),
                ('enabled', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['display_name', 'base_url'],
            },
        ),
        migrations.AddField(
            model_name='inbox',
            name='source_node',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.SET_NULL, related_name='inbox_items', to='SocialDistribution.remotenode'),
        ),
    ]

