from django.db import models


class Note(models.Model):
    """A single sticky note on the board."""

    COLOUR_CHOICES = [
        ('yellow', 'Yellow'),
        ('pink', 'Pink'),
        ('blue', 'Blue'),
        ('green', 'Green'),
        ('orange', 'Orange'),
    ]

    title = models.CharField(max_length=100)
    content = models.TextField(max_length=1000)
    colour = models.CharField(max_length=10, choices=COLOUR_CHOICES, default='yellow')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title
