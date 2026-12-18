from django import forms

from .models import Todo


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ["title", "description", "completed"]  # created_at is not editable
        labels = {
            "title": "Title",
            "description": "Description (optional)",
            "completed": "Completed",
        }
        widgets = {
            "title": forms.TextInput(attrs={"maxlength": 150}),
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if not title:
            raise forms.ValidationError("Title cannot be empty or only spaces.")
        if len(title) > 150:
            raise forms.ValidationError("Title must be 150 characters or fewer.")
        return title
