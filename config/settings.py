
import os
from dotenv import load_dotenv
from crewai import LLM

# Load API keys from the .env file
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")


def check_configuration():
    """Check whether required API keys are configured."""

    print("NEXUS AI Configuration Check")

    if OPENAI_API_KEY:
        print("OpenAI API Key: Configured")
    else:
        print("OpenAI API Key: Not configured")

    if SERPER_API_KEY:
        print("Serper API Key: Configured")
    else:
        print("Serper API Key: Not configured")


def get_llm():
    """Create the OpenAI language model for NEXUS AI."""

    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing. Check your .env file."
        )

    return LLM(
        model="openai/gpt-4.1-mini",
        api_key=OPENAI_API_KEY,
        temperature=0.2
    )


if __name__ == "__main__":
    check_configuration()
