
import re


def check_evidence(response, verified_information):
    """
    Rule-based sentence-level evidence validation.

    Each response sentence is checked against the
    information retrieved from the FAISS knowledge base.
    """

    safe_response = (
        "Sorry, I could not verify all the information "
        "in this response. Please contact customer support."
    )

    if not verified_information or not verified_information.strip():
        return {
            "approved": False,
            "message": "No verified information is available.",
            "supported_sentences": [],
            "unsupported_sentences": [],
            "response": safe_response
        }

    if not response or not response.strip():
        return {
            "approved": False,
            "message": "The response is empty.",
            "supported_sentences": [],
            "unsupported_sentences": [],
            "response": "Sorry, I could not prepare an answer."
        }

    # Split the AI response into individual sentences
    sentences = re.split(r'(?<=[.!?])\s+', response.strip())

    # Convert evidence into lowercase words
    evidence_words = set(
        re.findall(r"\b[a-zA-Z0-9]+\b", verified_information.lower())
    )

    stop_words = {
        "the", "a", "an", "is", "are", "to", "of",
        "and", "or", "in", "on", "for", "with",
        "their", "your", "can", "be", "when", "how",
        "it", "this", "that", "from", "by", "you",
        "we", "our", "they", "will", "should"
    }

    supported_sentences = []
    unsupported_sentences = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_words = set(
            re.findall(r"\b[a-zA-Z0-9]+\b", sentence.lower())
        )

        important_words = sentence_words - stop_words

        # Check whether the sentence contains enough
        # words from the retrieved evidence.
        if not important_words:
            unsupported_sentences.append(sentence)
            continue

        matching_words = important_words.intersection(evidence_words)

        match_ratio = len(matching_words) / len(important_words)

        if match_ratio >= 0.60:
            supported_sentences.append(sentence)
        else:
            unsupported_sentences.append(sentence)

    # Approve only when every sentence passes
    approved = (
        len(supported_sentences) > 0
        and len(unsupported_sentences) == 0
    )

    if approved:
        final_response = " ".join(supported_sentences)
        message = "All sentences passed the keyword evidence check."
    else:
        final_response = safe_response
        message = "One or more sentences could not be verified."

    return {
        "approved": approved,
        "message": message,
        "supported_sentences": supported_sentences,
        "unsupported_sentences": unsupported_sentences,
        "response": final_response
    }
