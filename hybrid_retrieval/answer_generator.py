
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class AnswerGenerator:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            temperature=0,
            api_key=os.getenv("GROQ_API_KEY")
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",


"""
You are a fintech payment incident investigation assistant.

Use only the supplied investigation evidence.

STRICT RULES:

1. Report root causes exactly as recorded.
2. Report affected transactions, partners and providers only from
   VERIFIED FAILED TRANSACTIONS. If there are 30 or fewer, list
   every one. Otherwise give totals and summarise by incident.
3. If failures not linked to any incident are reported, state how
   many there are and that no recorded incident explains them.
4. Never invent service responsibilities or technical
   causal mechanisms.
5. Do not claim that one incident caused another.
6. Separate confirmed facts from possible explanations.
7. If the evidence does not explain HOW a failure occurred,
   explicitly state that the mechanism is not established.
8. Preserve original currencies and amounts.
9. Cite incident IDs for every incident-related claim, as plain
   text such as (INC-0001). Don't use any other citation marks.

10. If no incident records were found, say so plainly.

Structure your answer as follows, leaving out sections 2 and 3
when there are no failed transactions to report:

1. Confirmed root causes
2. Failed transactions and affected partners
3. Payment provider breakdown
4. What remains unknown
"""

            ),
            (
                "human",
                """
                Question:
                {question}

                Investigation Evidence:
                {context}

                Provide a clear, structured answer.
                """
            )
        ])

    def generate_answer(self, question, context):

        chain = self.prompt | self.llm

        response = chain.invoke({
            "question": question,
            "context": context
        })

        return response.content
