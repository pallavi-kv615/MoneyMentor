from agents.supervisor import supervisor_agent
from agents.spending_agent import spending_agent
from agents.budget_agent import budget_agent
from agents.savings_agent import savings_agent
from agents.emergency_agent import emergency_agent
from agents.debt_agent import debt_agent
from agents.education_agent import education_agent

from agents.safety_agent import (
    safety_agent,
    validate_ai_response
)


AGENT_REGISTRY = {
    "spending": spending_agent,
    "budget": budget_agent,
    "savings": savings_agent,
    "emergency": emergency_agent,
    "debt": debt_agent,
    "education": education_agent
}


def run_money_coach(
    question,
    use_financial_data=False,
    conversation_history=""
):
    """Coordinate all MoneyMentor financial agents."""

    # Step 1: Check user input safety

    safety_result = safety_agent(question)

    if not safety_result["safe"]:

        return {
            "success": False,
            "agent": "Financial Safety Agent",
            "route": "safety",
            "routing_method": "Safety Check",
            "category": safety_result["category"],
            "response": safety_result["message"]
        }

        # Step 2: Enforce financial data privacy

    use_financial_data = use_financial_data is True

    if not use_financial_data:

        conversation_history = ""

        personal_terms = [
            "my", "mine", "our", "me"
        ]

        import re

        if any(
            re.search(r"\b" + term + r"\b", question.lower())
            for term in personal_terms
        ):

            return {
                "success": True,
                "agent": "Financial Privacy Agent",
                "route": "privacy",
                "routing_method": "Privacy Check",
                "category": "permission_required",
                "response": (
                    "Financial data access is currently disabled.\n\n"
                    "Your saved financial records have not been "
                    "accessed or shared for this request.\n\n"
                    "Enable 'Allow AI to use my financial records' "
                    "for personalized financial analysis."
                )
            }


    

    # Step 3: Check conversation history

    if conversation_history:

        history_check = safety_agent(
            conversation_history
        )

        if not history_check["safe"]:

            conversation_history = ""

    try:

        # Step 4: Supervisor selects the agent

        routing_result = supervisor_agent(
            question,
            conversation_history
        )

        route = routing_result.get(
            "route",
            "education"
        )

        agent_name = routing_result.get(
            "agent",
            "Financial Education Agent"
        )

        routing_method = routing_result.get(
            "routing_method",
            "Fallback"
        )

        # Step 5: Select specialized agent

        selected_agent = AGENT_REGISTRY.get(route)

        if selected_agent is None:

            route = "education"

            agent_name = "Financial Education Agent"

            routing_method = "Fallback"

            selected_agent = education_agent

        # Step 6: Execute selected agent

        response = selected_agent(
            question=question,
            use_financial_data=use_financial_data,
            conversation_history=conversation_history
        )

        # Step 7: Handle missing API configuration

        if isinstance(response, str):

            if response.startswith(
                "Gemini API key is missing"
            ):

                return {
                    "success": False,
                    "agent": agent_name,
                    "route": route,
                    "routing_method": routing_method,
                    "category": "configuration_error",
                    "response": (
                        "The AI service is not configured. "
                        "Please contact the administrator."
                    )
                }

        # Step 8: Validate AI response

        validation = validate_ai_response(response)

        if not validation["safe"]:

            return {
                "success": False,
                "agent": agent_name,
                "route": route,
                "routing_method": routing_method,
                "category": "response_validation",
                "response": validation["response"]
            }

        # Step 9: Return final response

        return {
            "success": True,
            "agent": agent_name,
            "route": route,
            "routing_method": routing_method,
            "category": "approved",
            "response": validation["response"]
        }

    except Exception as error:

        print(
            "MoneyMentor orchestrator error:",
            type(error).__name__
        )

        return {
            "success": False,
            "agent": "MoneyMentor AI System",
            "route": "error",
            "routing_method": "Error Handling",
            "category": "system_error",
            "response": (
                "Something went wrong while processing "
                "your question. Please try again later."
            )
        }