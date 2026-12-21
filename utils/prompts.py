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
