
from agents.nexus_crew import create_nexus_crew
from knowledge.faq_rag import retrieve_faq_information
from guardrails.evidence_guardrail import check_evidence


def main():

    # STEP 1: Get the customer question
    customer_query = "How can I check my order status?"

    print("=" * 60)
    print("NEXUS AI - INTELLIGENT ECOMMERCE SUPPORT")
    print("=" * 60)

    print("\nCUSTOMER QUESTION:")
    print(customer_query)

    # STEP 2: Run the six-agent CrewAI workflow
    print("\nStarting NEXUS AI CrewAI workflow...")

    crew = create_nexus_crew(customer_query)

    crew_result = crew.kickoff()

    ai_response = str(crew_result)

    print("\nCrewAI execution completed.")

    # STEP 3: Retrieve FAQ evidence from FAISS
    print("\nRetrieving FAQ evidence from FAISS...")

    verified_information = retrieve_faq_information(customer_query)

    if verified_information:
        print("FAQ evidence retrieved successfully.")
        print("\nRetrieved FAQ Evidence:")
        print(verified_information)
    else:
        print("No FAQ evidence available.")

    # STEP 4: Validate the AI response
    print("\nChecking AI response using Evidence Guardrail...")

    validation_result = check_evidence(
        ai_response,
        verified_information
    )

    # STEP 5: Display validation results
    print("\n" + "=" * 60)
    print("EVIDENCE GUARDRAIL RESULT")
    print("=" * 60)

    print("Approval Status:", validation_result["approved"])
    print("Guardrail Message:", validation_result["message"])

    print("\nSupported Sentences:")
    for sentence in validation_result["supported_sentences"]:
        print("-", sentence)

    print("\nUnsupported Sentences:")
    for sentence in validation_result["unsupported_sentences"]:
        print("-", sentence)

    # STEP 6: Display final customer response
    print("\n" + "=" * 60)
    print("FINAL CUSTOMER RESPONSE")
    print("=" * 60)

    print(validation_result["response"])

    print("\n" + "=" * 60)
    print("NEXUS AI WORKFLOW COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
