from django.test import TestCase
from django.contrib.auth.models import Group, User
from django.urls import reverse

from .models import Entry


class JournalAccessTests(TestCase):
    def test_signup_assigns_journal_permissions_and_logs_user_in(self):
        response = self.client.post(
            reverse('journal:signup'),
            {
                'username': 'jordan',
                'email': 'jordan@example.com',
                'password1': 'Kettle-garden-248!',
                'password2': 'Kettle-garden-248!',
            },
        )

        self.assertRedirects(response, reverse('journal:entry_list'))
        user = User.objects.get(username='jordan')
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)
        self.assertTrue(user.groups.filter(name='Journal Members').exists())
        self.assertTrue(user.has_perm('journal.view_entry'))
        self.assertTrue(user.has_perm('journal.add_entry'))

    def test_user_can_create_read_update_and_delete_owned_entry(self):
        user = User.objects.create_user(username='writer', password='Kettle-garden-248!')
        user.groups.add(Group.objects.get(name='Journal Members'))
        self.client.force_login(user)

        create_response = self.client.post(
            reverse('journal:entry_create'),
            {'title': 'A good day', 'body': 'A quiet walk and coffee.'},
        )
        entry = Entry.objects.get(owner=user)
        self.assertRedirects(create_response, reverse('journal:entry_detail', args=[entry.pk]))
        self.assertContains(self.client.get(reverse('journal:entry_list')), 'A good day')
        self.assertContains(self.client.get(reverse('journal:entry_detail', args=[entry.pk])), 'A quiet walk')

        update_response = self.client.post(
            reverse('journal:entry_update', args=[entry.pk]),
            {'title': 'A better day', 'body': 'A quiet walk and excellent coffee.'},
        )
        self.assertRedirects(update_response, reverse('journal:entry_detail', args=[entry.pk]))
        entry.refresh_from_db()
        self.assertEqual(entry.title, 'A better day')

        confirm_response = self.client.get(reverse('journal:entry_delete', args=[entry.pk]))
        self.assertContains(confirm_response, 'permanently deleted')
        delete_response = self.client.post(reverse('journal:entry_delete', args=[entry.pk]))
        self.assertRedirects(delete_response, reverse('journal:entry_list'))
        self.assertFalse(Entry.objects.filter(pk=entry.pk).exists())

    def test_entries_are_private_and_journal_requires_login(self):
        owner = User.objects.create_user(username='owner', password='Kettle-garden-248!')
        other = User.objects.create_user(username='other', password='Kettle-garden-248!')
        members = Group.objects.get(name='Journal Members')
        owner.groups.add(members)
        other.groups.add(members)
        entry = Entry.objects.create(owner=owner, title='Private', body='Not for anyone else.')

        response = self.client.get(reverse('journal:entry_list'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('journal:entry_list')}")

        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse('journal:entry_detail', args=[entry.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('journal:entry_update', args=[entry.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('journal:entry_delete', args=[entry.pk])).status_code, 404)

    def test_logout_uses_post(self):
        user = User.objects.create_user(username='signedin', password='Kettle-garden-248!')
        self.client.force_login(user)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_pink_glow_button_is_only_rendered_for_staff_and_superusers(self):
        member = User.objects.create_user(username='member', password='Kettle-garden-248!')
        member.groups.add(Group.objects.get(name='Journal Members'))
        self.client.force_login(member)
        self.assertNotContains(
            self.client.get(reverse('journal:entry_list')),
            'admin-glow-button',
        )

        staff = User.objects.create_user(
            username='staff',
            password='Kettle-garden-248!',
            is_staff=True,
        )
        staff.groups.add(Group.objects.get(name='Journal Members'))
        self.client.force_login(staff)
        self.assertContains(
            self.client.get(reverse('journal:entry_list')),
            'admin-glow-button',
        )

        superuser = User.objects.create_superuser(
            username='root',
            email='root@example.com',
            password='Kettle-garden-248!',
        )
        self.client.force_login(superuser)
        self.assertContains(
            self.client.get(reverse('journal:entry_list')),
            'admin-glow-button',
        )
