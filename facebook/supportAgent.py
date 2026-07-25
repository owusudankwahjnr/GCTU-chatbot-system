# facebook/supportAgent.py
from django.db.models import Q, Count
from django.utils import timezone
import logging
from customer_support.models import ChatSession, CustomerServiceAgent
from waapi_project.utils.aiAgent import ask_agent  # Shared AI agent
from .fbapi_client import send_text_message


logger = logging.getLogger(__name__)

def assign_agent_to_user(user_number: str, platform: str = 'facebook') -> str:
    """
    Assign a customer service agent to a user based on their user_number and platform.
    """
    chat, created = ChatSession.objects.get_or_create(
        user_number=user_number,
        app_platform=platform.upper(),
        is_active=True,
        defaults={"started_at": timezone.now()}
    )

    if chat.assigned_agent:
        logger.info(f"User {user_number} already assigned to agent {chat.assigned_agent.user.username}")
        return f"You're already connected to {chat.assigned_agent.user.first_name}."

    available_agents = (
        CustomerServiceAgent.objects
        .filter(is_available=True)
        .annotate(active_sessions=Count('chats', filter=Q(chats__is_active=True)))
        .order_by('active_sessions', 'id')
    )

    if available_agents.exists():
        assigned_agent = available_agents.first()
        chat.assigned_agent = assigned_agent
        chat.save()
        logger.info(f"Assigned agent {assigned_agent.user.username} to user {user_number}")
        return f"You are now connected with our customer service agent: {assigned_agent.user.first_name}."
    else:
        logger.warning(f"No available agents for user {user_number}")
        return "All our customer service agents are currently busy. Please wait while we connect you."


class SupportAgent:
    def __init__(self):
        self.state = "ai"

    def reset(self):
        self.state = "ai"

    def initial_message(self):
        return (
            "2. To speak to a human agent"
        )

    def fallback_with_agent(self, user_input: str) -> str:
        """
        Handle user input with AI and provide fallback to human agent.
        """
        try:
            agent_response = ask_agent(user_input)

            if agent_response and "I don't have that information" not in agent_response:
                if self.state == "ai":
                    initial_convo = self.initial_message()
                    return (
                        f"{agent_response}\n\n"
                        f"If this doesn’t resolve your issue, you can reply with:\n{initial_convo}"
                    )
                else:
                    return (
                        f"{agent_response}\n\n"
                        f"If this doesn’t resolve your issue, reply with '2' or 'agent' to speak to a human."
                    )
            else:
                return (
                    "I'm sorry, I couldn't figure out what you meant. "
                    "This may be something a human agent can help with.\n"
                    "Reply with '2', 'customer', or 'agent' to talk to a customer service personnel."
                )
        except Exception as e:
            logger.error(f"Error processing user input: {str(e)}")
            return (
                "An error occurred while processing your request. "
                "Please try again or reply with '2', 'customer', or 'agent' to talk to a human."
            )

    def handle_input(self, user_input: str, user_number: str, platform: str = 'facebook') -> str or None:
        """
        Process user input and return a response or None if already handled by an agent.
        """
        if not user_input:
            logger.warning(f"Empty input received for user {user_number}")
            return "Please provide a valid message."

        user_input = user_input.lower().strip()
        logger.info(f"Processing input for user {user_number}: {user_input}")

        # Check if user is already in an active session with an agent
        chat = ChatSession.objects.filter(
            user_number=user_number,
            app_platform=platform.upper(),
            is_active=True
        ).order_by("-started_at").first()

        if chat and chat.assigned_agent:
            logger.info(f"User {user_number} is in an active session with agent {chat.assigned_agent.user.username}")
            return None  # Let the human agent handle it

        # Handle specific commands to request human agent
        if user_input in ["2", "customer", "agent", "help from human", "customer support"]:
            return assign_agent_to_user(user_number, platform)

        # Process with AI
        return self.fallback_with_agent(user_input)


agent = SupportAgent()


def chat_with_user(message: str, user_number: str, platform: str = 'facebook') -> str:
    """
    Entry point for handling user messages on the specified platform.
    """
    return agent.handle_input(message, user_number, platform)