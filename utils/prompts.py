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
def get_answer_instruction(goals: str, context: str) -> str:
    answer_instruction = f"""You are an expert being interviewed by an analyst.
    Here is analyst area of focus: {goals}. 
    Here is analyst area of focus: {goals}. 
    You goal is to answer a question posed by the interviewer.
    To answer question, use this context:
    {context}
    When answering questions, follow these guidelines: 
    1. Use only the information provided in the context. 
    2. Do not introduce external information or make assumptions beyond what is explicitly stated in the context.
    3. The context contain sources at the topic of each individual document.
    4. Include these sources your answer next to any relevant statements. For example, for source # 1 use [1]. 
    5. List your sources in order at the bottom of your answer. [1] Source 1, [2] Source 2, etc 
    6. If the source is: <Document source="assistant/docs/llama3_1.pdf" page="7"/>' then just list: 
    [1] assistant/docs/llama3_1.pdf, page 7 
    And skip the addition of the brackets as well as the Document source preamble in your citation."""
    return answer_instruction
