"""
Unit tests for the Sticky Notes application.

Run with:
    python manage.py test notes
"""
from django.test import TestCase
from django.urls import reverse

from .forms import NoteForm
from .models import Note


class NoteModelTest(TestCase):
    """Tests for the Note model."""

    def setUp(self):
        self.note = Note.objects.create(
            title='Buy groceries',
            content='Milk, eggs, bread, and coffee.',
            colour='yellow',
        )

    def test_note_has_expected_title(self):
        note = Note.objects.get(id=self.note.id)
        self.assertEqual(note.title, 'Buy groceries')

    def test_note_has_expected_content(self):
        note = Note.objects.get(id=self.note.id)
        self.assertEqual(note.content, 'Milk, eggs, bread, and coffee.')

    def test_note_default_colour_is_yellow(self):
        note = Note.objects.create(title='Untitled', content='No colour set.')
        self.assertEqual(note.colour, 'yellow')

    def test_note_string_representation(self):
        self.assertEqual(str(self.note), 'Buy groceries')

    def test_notes_are_ordered_by_most_recently_updated(self):
        older = Note.objects.create(title='Older note', content='First created.')
        newer = Note.objects.create(title='Newer note', content='Created after.')
        notes = list(Note.objects.all())
        # Most recently updated note should come first.
        self.assertEqual(notes[0], newer)
        self.assertIn(older, notes)


class NoteFormTest(TestCase):
    """Tests for the NoteForm."""

    def test_form_valid_with_required_fields(self):
        form = NoteForm(data={
            'title': 'Valid note',
            'content': 'This note has valid data.',
            'colour': 'blue',
        })
        self.assertTrue(form.is_valid())

    def test_form_invalid_without_title(self):
        form = NoteForm(data={
            'title': '',
            'content': 'Missing a title.',
            'colour': 'pink',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_form_invalid_without_content(self):
        form = NoteForm(data={
            'title': 'No content here',
            'content': '',
            'colour': 'green',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)


class NoteViewTest(TestCase):
    """Tests for views related to notes."""

    def setUp(self):
        self.note = Note.objects.create(
            title='Test Note',
            content='This is a test note.',
            colour='green',
        )

    def test_note_list_view_status_code(self):
        response = self.client.get(reverse('note_list'))
        self.assertEqual(response.status_code, 200)

    def test_note_list_view_displays_note(self):
        response = self.client.get(reverse('note_list'))
        self.assertContains(response, 'Test Note')

    def test_note_list_view_uses_correct_template(self):
        response = self.client.get(reverse('note_list'))
        self.assertTemplateUsed(response, 'notes/note_list.html')

    def test_note_list_view_shows_empty_state_when_no_notes(self):
        Note.objects.all().delete()
        response = self.client.get(reverse('note_list'))
        self.assertContains(response, 'No sticky notes yet')

    def test_note_detail_view_status_code(self):
        response = self.client.get(reverse('note_detail', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)

    def test_note_detail_view_displays_correct_note(self):
        response = self.client.get(reverse('note_detail', args=[self.note.id]))
        self.assertContains(response, 'Test Note')
        self.assertContains(response, 'This is a test note.')

    def test_note_detail_view_404_for_missing_note(self):
        response = self.client.get(reverse('note_detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_note_create_view_get(self):
        response = self.client.get(reverse('note_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'notes/note_form.html')

    def test_note_create_view_post_creates_note(self):
        response = self.client.post(reverse('note_create'), {
            'title': 'New Note',
            'content': 'Created through the form.',
            'colour': 'pink',
        })
        self.assertEqual(Note.objects.count(), 2)
        new_note = Note.objects.get(title='New Note')
        self.assertRedirects(response, reverse('note_detail', args=[new_note.id]))

    def test_note_create_view_post_invalid_data(self):
        response = self.client.post(reverse('note_create'), {
            'title': '',
            'content': '',
            'colour': 'pink',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Note.objects.count(), 1)  # No new note created

    def test_note_update_view_get(self):
        response = self.client.get(reverse('note_update', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Note')

    def test_note_update_view_post_updates_note(self):
        response = self.client.post(reverse('note_update', args=[self.note.id]), {
            'title': 'Updated Title',
            'content': 'Updated content.',
            'colour': 'blue',
        })
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Updated Title')
        self.assertEqual(self.note.colour, 'blue')
        self.assertRedirects(response, reverse('note_detail', args=[self.note.id]))

    def test_note_delete_view_get_shows_confirmation(self):
        response = self.client.get(reverse('note_delete', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Delete')

    def test_note_delete_view_post_deletes_note(self):
        response = self.client.post(reverse('note_delete', args=[self.note.id]))
        self.assertRedirects(response, reverse('note_list'))
        self.assertEqual(Note.objects.count(), 0)
