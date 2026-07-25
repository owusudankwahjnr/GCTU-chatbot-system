# project/waapi_project/utils/supportAgent.py
from waapi_project.utils.aiAgent import ask_agent
from customer_support.models import ChatSession, CustomerServiceAgent
from django.utils import timezone
from django.db.models import Count, Q


def assign_agent_to_user(phone_number: str) -> str:
    chat, created = ChatSession.objects.get_or_create(
        user_number=phone_number,
        is_active=True,
        defaults={"started_at": timezone.now()}
    )

    if chat.assigned_agent:
        return f"You're already connected to {chat.assigned_agent.user.first_name}."

    # Get available agents with count of active sessions
    available_agents = (
        CustomerServiceAgent.objects
        .filter(is_available=True)
        .annotate(active_sessions=Count('chats', filter=Q(chats__is_active=True)))
        .order_by('active_sessions', 'id')  # Least active sessions first, then by ID for tiebreak
    )

    if available_agents.exists():
        assigned_agent = available_agents.first()
        chat.assigned_agent = assigned_agent
        chat.save()
        return f"You are now connected with our customer service agent: {assigned_agent.user.first_name}."
    else:
        return "All our customer service agents are currently busy. Please wait while we connect you."


class SupportAgent:
    def __init__(self):
        self.state = "ai"

    def reset(self):
        self.state = "ai"

    def initial_message(self):
        return (
            "1. For Password Reset\n"
        )

    def fallback_with_agent(self, user_input: str) -> str:
        agent_response = ask_agent(user_input)

        if agent_response and "I don't have that information" not in agent_response:
            if self.state == "ai":
                inital_convo = self.initial_message()
                return (
                    f"{agent_response}\n\n"
                    f"If this doesn’t resolve your issue, you can reply with: \n {inital_convo} 2. or 'customer' or 'agent' to speak to a human."
                )
            else:
                return (
                    f"{agent_response}\n\n"
                    f"If this doesn’t resolve your issue, you can reply with 'customer' or 'agent' to speak to a human."
                )
        else:

            return (
                "I'm sorry, I couldn't figure out what you meant. "
                "This may be something a human agent can help with.\n"
                "Reply with '2' or 'customer' to talk to a customer service personnel."
            )

    def handle_input(self, user_input: str, phone_number: str) -> str or None:
        user_input = user_input.lower().strip()

        chat = ChatSession.objects.filter(user_number=phone_number, is_active=True).order_by("-started_at").first()
        if chat:
            return None


        print(user_input.lower())

        if "help from human" == user_input.lower() or "customer support" == user_input.lower():
            return assign_agent_to_user(phone_number)
        else:
            agent_response = ask_agent(user_input)

            return agent_response



# Entry point for external usage
agent = SupportAgent()


def chat_with_user(message: str, phone_number: str) -> str:
    return agent.handle_input(message, phone_number)

# Example dialogue
# chat_with_user("hi")          # → Main menu
# chat_with_user("1")           # → Password reset menu
# chat_with_user("2")           # → LMS info
# chat_with_user("thanks")      # → AI fallback
#
# while True:
#     msg = input("You: ")
#     chat_with_user(msg)
#     if msg == "exit":
#         break
