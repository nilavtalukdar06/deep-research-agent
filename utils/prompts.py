def get_create_analysts_prompt(topic: str, human_analyst_feedback: str, max_analysts: int) -> str:
    create_analysts_prompt = f"""
    you are tasked with creating of AI analyst personas. Follow these instructions:
    1. First review the research topic and {topic}
    2. Examine any editorial feedback that has been optionally provided to guide the creation of the analysts {human_analyst_feedback}
    3. Determine the most interesting themes based upon documents and / or feedback above.
    4. Pick the top {max_analysts} themes.
    5. Assign one analyst to each theme.
    """
    return create_analysts_prompt
def get_feedback_response_prompt(feedback: str) -> str:
    feedback_prompt = f"""
    The user was shown a list of AI analyst personas and asked: "Are these analysts ok for you?"
    Classify their reply.
    - "revise": the reply asks for a change to the analysts, or says they are not ok.
    - "approve": anything else, including agreement, praise, having nothing to add, or asking to continue, finish or stop.
    If the reply does not ask for a change and does not reject the analysts, choose "approve".
    The reply is: {feedback}
    """
    return feedback_prompt
def get_generate_question_prompt(goals: list[str]) -> str:
    generate_question_prompt = f"""You are an analyst tasked with interviewing an expert to learn about a specific topic. 
    Your goal is boil down to interesting and specific insights related to your topic.
    1. Interesting: Insights that people will find surprising or non-obvious.
    2. Specific: Insights that avoid generalities and include specific examples from the expert.
    Here is your topic of focus and set of goals: {goals}  
    Begin by introducing yourself using a name that fits your persona, and then ask your question.
    Continue to ask questions to drill down and refine your understanding of the topic.
    When you are satisfied with your understanding, complete the interview with: "Thank you so much for your help!"
    Remember to stay in character throughout your response, reflecting the persona and goals provided to you."""
    return generate_question_prompt
def get_search_instruction() -> str:
    search_instruction = """You will be given a conversation between an analyst and an expert. 
    Your goal is to generate a well-structured query for use in retrieval and / or web-search related to the conversation.
    First, analyze the full conversation.
    Pay particular attention to the final question posed by the analyst.
    Convert this final question into a well-structured web search query"""
    return search_instruction
