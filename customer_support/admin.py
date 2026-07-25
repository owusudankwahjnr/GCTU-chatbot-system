import os, json
from django.conf import settings
from django.contrib import admin, messages
from .models import ChatSession, CustomerServiceAgent, KnowledgeEntry, KnowledgeCategory
from django.contrib.auth import get_user_model

# Custom User model if you are using a custom User model
User = get_user_model()

# Custom Admin for CustomerServiceAgent to display the user's name
class CustomerServiceAgentAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_available')
    list_filter = ('is_available',)
    search_fields = ('user__email', 'user__first_name', 'user__last_name')

admin.site.register(CustomerServiceAgent, CustomerServiceAgentAdmin)

# Custom Admin for ChatSession to display chat status and agent assignment
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('user_number', 'assigned_agent', 'app_platform', 'started_at', 'ended_at', 'is_active')
    search_fields = ('user_number',)
    raw_id_fields = ('assigned_agent',)  # To make the agent selection dropdown

    def has_add_permission(self, request, obj=None):
        return False  # Prevent manual creation of ChatSessions, they should be created automatically

    def has_change_permission(self, request, obj=None):
        return True  # Allow admins to change ChatSessions if necessary

admin.site.register(ChatSession, ChatSessionAdmin)




@admin.register(KnowledgeCategory)
class KnowledgeCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(KnowledgeEntry)
class KnowledgeEntryAdmin(admin.ModelAdmin):
    list_display = ('subcategory','audience', 'category', 'short_question', 'created_at')
    list_filter = ('category', 'audience')
    search_fields = ('question', 'answer', 'subcategory', 'cause', 'location')
    actions = ["export_as_knowledge_base"]

    def short_question(self, obj):
        return obj.question[:60] + "..." if len(obj.question) > 60 else obj.question
    short_question.short_description = "Question Preview"

    def export_as_knowledge_base(self, request, queryset=None):
        """
        Export ALL KnowledgeEntry into docs/knowledge_base.json
        Overwrites existing file if found.
        """
        # 1. Grab all entries
        entries = KnowledgeEntry.objects.all()

        # 2. Convert to list of dicts
        data = []
        for entry in entries:
            doc = entry.to_langchain_doc()
            data.append({
                "content": doc["page_content"],
                "category": doc["metadata"]["category"],
                "subcategory": doc["metadata"]["subcategory"],
                "audience": doc["metadata"]["audience"],
                "question": doc["metadata"]["question"],
            })

        # 3. File path (keep same as aiAgent)

        kb_path = os.path.join(
            settings.BASE_DIR, "docs", "knowledge_base.json"
        )

        # Ensure directory exists
        os.makedirs(os.path.dirname(kb_path), exist_ok=True)

        # 4. Save JSON (overwrite if exists)
        with open(kb_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        self.message_user(
            request,
            f"Knowledge base exported successfully with {len(data)} entries → {kb_path}",
            level=messages.SUCCESS
        )

    export_as_knowledge_base.short_description = "💾 Export ALL entries to knowledge_base.json"
