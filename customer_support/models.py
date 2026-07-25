# customer_support/models.py
from datetime import datetime, timezone
from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now

class CustomerServiceAgent(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class ChatSession(models.Model):
    user_number = models.CharField(max_length=255)  # WhatsApp number
    assigned_agent = models.ForeignKey(CustomerServiceAgent, null=True, blank=True, on_delete=models.SET_NULL, related_name='chats')
    app_platform = models.CharField(max_length=255, null=True, blank=True, default="WHATSAPP")
    user_name = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    def end_chat(self):
        self.is_active = False
        self.ended_at = datetime.now(timezone.utc)
        self.save()
        if self.assigned_agent:
            self.assigned_agent.is_available = True
            self.assigned_agent.save()

    def __str__(self):
        return f"{self.user_number} ({'Active' if self.is_active else 'Ended'})"


class KnowledgeCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class KnowledgeEntry(models.Model):
    category = models.ForeignKey(
        KnowledgeCategory,
        on_delete=models.CASCADE,
        related_name="entries",
        help_text="Select or create the category this entry belongs to."
    )
    subcategory = models.CharField(
        max_length=100,
        help_text="Specific topic under the category, e.g. 'ERP - Staff'"
    )
    question = models.CharField(
        max_length=300,
        help_text="Natural-language question users are likely to ask"
    )
    answer = models.TextField(
        help_text="Full response to the question. Be direct and clear."
    )
    cause = models.TextField(
        blank=True, null=True,
        help_text="Why this issue may occur (optional)"
    )
    location = models.TextField(
        blank=True, null=True,
        help_text="Where to go or who to contact (optional)"
    )
    audience = models.CharField(
        max_length=20,
        choices=[('student', 'Student'), ('staff', 'Staff'), ('all', 'All')],
        default='all',
        help_text="Who this answer applies to"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.category.name}] {self.subcategory} — {self.question[:40]}..."

    def to_langchain_doc(self):
        """Format this entry into a LangChain Document."""
        context_parts = [self.answer]
        if self.cause:
            context_parts.append(f"Possible Cause: {self.cause}")
        if self.location:
            context_parts.append(f"Location/Contact: {self.location}")
        return {
            "page_content": "\n".join(context_parts),
            "metadata": {
                "category": self.category.name,
                "subcategory": self.subcategory,
                "audience": self.audience,
                "question": self.question,
            }
        }
