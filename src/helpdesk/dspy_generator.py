
import os

import dspy
from dotenv import load_dotenv

# --------------------------------------------------
# Python 3.10.0 compatibility workarounds for DSPy 3.5
# --------------------------------------------------

from dspy._vendor.lm15.types import TextPart
from dspy._vendor.lm15.credentials import ApiKey


# Fix TextPart.type initialization
_original_textpart_post_init = TextPart.__post_init__

def _fixed_textpart_post_init(self):
    _original_textpart_post_init(self)
    object.__setattr__(self, "type", "text")

TextPart.__post_init__ = _fixed_textpart_post_init


# Fix ApiKey.kind initialization
_original_apikey_post_init = ApiKey.__post_init__

def _fixed_apikey_post_init(self):
    _original_apikey_post_init(self)
    object.__setattr__(self, "kind", "api_key")

ApiKey.__post_init__ = _fixed_apikey_post_init

from dspy._vendor.lm15.types import ThinkingPart

_original_thinkingpart_post_init = ThinkingPart.__post_init__

def _fixed_thinkingpart_post_init(self):
    _original_thinkingpart_post_init(self)
    object.__setattr__(self, "type", "thinking")

ThinkingPart.__post_init__ = _fixed_thinkingpart_post_init

# --------------------------------------------------
# Environment configuration
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# DSPy signature
# --------------------------------------------------

class GroundedPolicyAnswer(dspy.Signature):
    """Answer employee IT questions using strictly the supplied evidence.

    Rules:
    1. Use only facts explicitly stated in the retrieved context.
    2. Never invent contact methods, timelines, required details,
       procedures, or actions.
    3. Do not turn a possible action into a guaranteed action.
    4. If a detail is not documented, explicitly say it is not
       specified in the retrieved policies.
    5. Distinguish mandatory requirements from recommendations.
    6. Give a concise, practical answer.
    """

    question: str = dspy.InputField(
        desc="Employee IT support question."
    )

    context: str = dspy.InputField(
        desc="Retrieved policy evidence. Treat this as the only source of facts."
    )

    answer: str = dspy.OutputField(
        desc="Concise answer containing only evidence-supported claims."
    )


# --------------------------------------------------
# DSPy answer generator
# --------------------------------------------------

class DSPyAnswerGenerator:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")
        groq_model = os.getenv("GROQ_MODEL")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing in .env")

        if not groq_model:
            raise ValueError("GROQ_MODEL is missing in .env")

        model_name = f"openai/{groq_model}"

        self.lm = dspy.LM(
            model=model_name,
            api_key=api_key,
            api_base="https://api.groq.com/openai/v1",
            model_type="chat",
            temperature=0.2,
            max_tokens=1024,
        )

        self.answer_program = dspy.Predict(
            GroundedPolicyAnswer
        )

    def generate(self, question, retrieved_chunks):

        if not retrieved_chunks:
            return (
                "I could not find relevant information "
                "in the available IT policies."
            )

        context_parts = []

        for chunk in retrieved_chunks:

            document = chunk.get("document_name", "Unknown")
            section = chunk.get("section", "Unknown")
            content = chunk.get("text", "")

            context_parts.append(
                f"""
Document: {document}
Section: {section}
Content:
{content}
"""
            )

        context = "\n\n".join(context_parts)

        with dspy.context(lm=self.lm):

            result = self.answer_program(
                question=question,
                context=context,
            )

        return result.answer.strip()
