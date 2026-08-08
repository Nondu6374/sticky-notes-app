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
        """Create a single note to use across the model tests."""
        self.note = Note.objects.create(
            title='Buy groceries',
            content='Milk, eggs, bread, and coffee.',
            colour='yellow',
        )

    def test_note_has_expected_title(self):
        """A saved note should be retrievable with the title it was given."""
        note = Note.objects.get(id=self.note.id)
        self.assertEqual(note.title, 'Buy groceries')

    def test_note_has_expected_content(self):
        """A saved note should be retrievable with the content it was given."""
        note = Note.objects.get(id=self.note.id)
        self.assertEqual(note.content, 'Milk, eggs, bread, and coffee.')

    def test_note_default_colour_is_yellow(self):
        """A note created without a colour should default to yellow."""
        note = Note.objects.create(title='Untitled', content='No colour set.')
        self.assertEqual(note.colour, 'yellow')

    def test_note_string_representation(self):
        """The string representation of a note should be its title."""
        self.assertEqual(str(self.note), 'Buy groceries')

    def test_notes_are_ordered_by_most_recently_updated(self):
        """Notes should be returned with the most recently updated one first."""
        older = Note.objects.create(title='Older note', content='First created.')
        newer = Note.objects.create(title='Newer note', content='Created after.')
        notes = list(Note.objects.all())
        # Most recently updated note should come first.
        self.assertEqual(notes[0], newer)
        self.assertIn(older, notes)


class NoteFormTest(TestCase):
    """Tests for the NoteForm."""

    def test_form_valid_with_required_fields(self):
        """The form should be valid when title, content, and colour are provided."""
        form = NoteForm(data={
            'title': 'Valid note',
            'content': 'This note has valid data.',
            'colour': 'blue',
        })
        self.assertTrue(form.is_valid())

    def test_form_invalid_without_title(self):
        """The form should be invalid, and flag the title field, when title is missing."""
        form = NoteForm(data={
            'title': '',
            'content': 'Missing a title.',
            'colour': 'pink',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_form_invalid_without_content(self):
        """The form should be invalid, and flag the content field, when content is missing."""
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
        """Create a single note to use across the view tests."""
        self.note = Note.objects.create(
            title='Test Note',
            content='This is a test note.',
            colour='green',
        )

    def test_note_list_view_status_code(self):
        """The note list page should load successfully."""
        response = self.client.get(reverse('note_list'))
        self.assertEqual(response.status_code, 200)

    def test_note_list_view_displays_note(self):
        """The note list page should display an existing note's title."""
        response = self.client.get(reverse('note_list'))
        self.assertContains(response, 'Test Note')

    def test_note_list_view_uses_correct_template(self):
        """The note list view should render the note_list.html template."""
        response = self.client.get(reverse('note_list'))
        self.assertTemplateUsed(response, 'notes/note_list.html')

    def test_note_list_view_shows_empty_state_when_no_notes(self):
        """The note list page should show an empty-state message when there are no notes."""
        Note.objects.all().delete()
        response = self.client.get(reverse('note_list'))
        self.assertContains(response, 'No sticky notes yet')

    def test_note_detail_view_status_code(self):
        """The note detail page should load successfully for an existing note."""
        response = self.client.get(reverse('note_detail', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)

    def test_note_detail_view_displays_correct_note(self):
        """The note detail page should display the correct title and content."""
        response = self.client.get(reverse('note_detail', args=[self.note.id]))
        self.assertContains(response, 'Test Note')
        self.assertContains(response, 'This is a test note.')

    def test_note_detail_view_404_for_missing_note(self):
        """Requesting the detail page for a non-existent note should return a 404."""
        response = self.client.get(reverse('note_detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_note_create_view_get(self):
        """A GET request to the create view should show the note form."""
        response = self.client.get(reverse('note_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'notes/note_form.html')

    def test_note_create_view_post_creates_note(self):
        """A valid POST to the create view should save a new note and redirect to it."""
        response = self.client.post(reverse('note_create'), {
            'title': 'New Note',
            'content': 'Created through the form.',
            'colour': 'pink',
        })
        self.assertEqual(Note.objects.count(), 2)
        new_note = Note.objects.get(title='New Note')
        self.assertRedirects(response, reverse('note_detail', args=[new_note.id]))

    def test_note_create_view_post_invalid_data(self):
        """An invalid POST to the create view should not create a note."""
        response = self.client.post(reverse('note_create'), {
            'title': '',
            'content': '',
            'colour': 'pink',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Note.objects.count(), 1)  # No new note created

    def test_note_update_view_get(self):
        """A GET request to the update view should show the form pre-filled with the note."""
        response = self.client.get(reverse('note_update', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Note')

    def test_note_update_view_post_updates_note(self):
        """A valid POST to the update view should save the changes and redirect to the note."""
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
        """A GET request to the delete view should show a confirmation page."""
        response = self.client.get(reverse('note_delete', args=[self.note.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Delete')

    def test_note_delete_view_post_deletes_note(self):
        """A POST to the delete view should remove the note and redirect to the list."""
        response = self.client.post(reverse('note_delete', args=[self.note.id]))
        self.assertRedirects(response, reverse('note_list'))
        self.assertEqual(Note.objects.count(), 0)
