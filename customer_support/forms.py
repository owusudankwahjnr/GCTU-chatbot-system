from django import forms
from .models import KnowledgeEntry, KnowledgeCategory

class KnowledgeEntryForm(forms.ModelForm):
    class Meta:
        model = KnowledgeEntry
        fields = [
            'category', 'subcategory', 'question',
            'answer', 'cause', 'location', 'audience'
        ]
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-select',
                'placeholder': 'Select a category...'
            }),
            'subcategory': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. ERP - Staff'
            }),
            'question': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'What would the user typically ask?'
            }),
            'answer': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Provide a clear and complete answer...',
                'rows': 6
            }),
            'cause': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Optional: explain the cause of the issue',
                'rows': 3
            }),
            'location': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Optional: who to contact or where to go',
                'rows': 3
            }),
            'audience': forms.Select(attrs={
                'class': 'form-select',
            }),
        }
        help_texts = {
            'category': 'Choose the general category this falls under.',
            'subcategory': 'Narrow down the topic under the category.',
            'question': 'Enter a natural-language question the user might ask.',
            'answer': 'Write a helpful and complete response to that question.',
            'cause': 'Explain why this issue happens (optional).',
            'location': 'Provide contact/location info for help (optional).',
            'audience': 'Specify who this info is meant for.',
        }

class KnowledgeCategoryForm(forms.ModelForm):
    class Meta:
        model = KnowledgeCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter a knowledge category name'
            })
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if KnowledgeCategory.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("This category already exists.")
        return name
