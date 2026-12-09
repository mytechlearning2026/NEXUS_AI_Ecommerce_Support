
import sys
from pathlib import Path

# Add the NEXUS AI project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from guardrails.evidence_guardrail import check_evidence


# Verified information retrieved from the FAISS FAQ
verified_information = """
Customers can contact customer support with their order ID
to check the latest order status.

Customers receive tracking information when available.
"""


# TEST 1: Supported response
supported_response = (
    "Customers can contact customer support with their order ID "
    "to check the latest order status."
)


# TEST 2: Unsupported response
unsupported_response = (
    "Customers can track orders through our mobile application "
    "using their phone number."
)


print("\n" + "=" * 60)
print("NEXUS AI - EVIDENCE GUARDRAIL TEST")
print("=" * 60)


# Run Test 1
print("\nTEST 1: SUPPORTED RESPONSE")
print("-" * 60)

result1 = check_evidence(
    supported_response,
    verified_information
)

print("Approval Status:", result1["approved"])
print("Message:", result1["message"])
print("Supported Sentences:", result1["supported_sentences"])
print("Unsupported Sentences:", result1["unsupported_sentences"])
print("Final Response:", result1["response"])


# Run Test 2
print("\nTEST 2: UNSUPPORTED RESPONSE")
print("-" * 60)

result2 = check_evidence(
    unsupported_response,
    verified_information
)

print("Approval Status:", result2["approved"])
print("Message:", result2["message"])
print("Supported Sentences:", result2["supported_sentences"])
print("Unsupported Sentences:", result2["unsupported_sentences"])
print("Final Response:", result2["response"])


# Final test summary
print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)

print("Test 1 Passed:", result1["approved"] is True)
print("Test 2 Passed:", result2["approved"] is False)

if result1["approved"] and not result2["approved"]:
    print("\nSUCCESS: Both guardrail tests passed!")
else:
    print("\nWARNING: Please review the guardrail test results.")

print("=" * 60)
