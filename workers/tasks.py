"""
RQ job definitions. Workers run these; args are serialized via Redis.
"""
from agent.factory import get_agent


def answer_question(question: str) -> str:
    """
    RQ job: run the RAG agent on a question and return the answer text.
    """
    agent = get_agent()
    run_response = agent.run(message=question, stream=False)
    content = run_response.content
    if content is None:
        return ""
    return content if isinstance(content, str) else str(content)
