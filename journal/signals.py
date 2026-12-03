from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def create_journal_members_group(sender, **kwargs):
    if sender.name != 'journal':
        return

    group, _ = Group.objects.get_or_create(name='Journal Members')
    permissions = Permission.objects.filter(
        content_type__app_label='journal',
        codename__in=[
            'view_entry',
            'add_entry',
            'change_entry',
            'delete_entry',
        ],
    )
    group.permissions.set(permissions)
