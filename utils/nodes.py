from typing import TypedDict
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, get_buffer_string
from langgraph.types import interrupt
from utils.objects import Analyst, FeedbackResponse, Perspectives, SearchQuery
from utils.states import GenerateAnalystsState, InterviewState, ResearchGraphState
from utils.models import model
from utils.prompts import get_answer_instruction, get_create_analysts_prompt, get_feedback_response_prompt, get_generate_question_prompt, get_intro_conclusion_instruction, get_report_writer_instruction, get_search_instruction, get_section_writer_instruction
from langchain_tavily import TavilySearch
load_dotenv()

def create_analysts(state: GenerateAnalystsState) -> TypedDict:
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback")
    prompt = get_create_analysts_prompt(topic, human_analyst_feedback, max_analysts)
    structured_model = model.with_structured_output(Perspectives)
    structured_outputs = structured_model.invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate these set of analysts")])
    summary = "\n\n".join(analyst.persona for analyst in structured_outputs.analysts)
    return {
        "analysts": structured_outputs.analysts,
        "messages": [AIMessage(content=f"Generated analysts:\n\n{summary}")],
    }
def human_feedback(state: GenerateAnalystsState) -> TypedDict:
    analysts = []
    for analyst in state.get("analysts", []):
        if hasattr(analyst, "model_dump"):
            analysts.append(analyst.model_dump())
        else:
            analysts.append(analyst)
    feedback = interrupt({
        "question": "Are these analysts ok for you?",
        "analysts": analysts,
        "instructions": "Return feedback to regenerate analysts or return continue/okay to approve and continue"
    })
    if feedback is None:
        return {"human_analyst_feedback": None}
    if isinstance(feedback, str):
        feedback = feedback.strip()
        if feedback == "":
            return {"human_analyst_feedback": None}
        prompt = get_feedback_response_prompt(feedback)
        strcutured_output = model.with_structured_output(FeedbackResponse).invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate the feedback response according to the given feedback")])
        if strcutured_output.decision == "revise":
            return {"human_analyst_feedback": feedback, "messages": [HumanMessage(content=feedback)]}
        return {"human_analyst_feedback": None, "messages": [HumanMessage(content=feedback)]}
    return {"human_analyst_feedback": None}
def generate_question(state: InterviewState):
    analyst = state.get("analyst")
    if isinstance(analyst, dict):
        analyst = Analyst.model_validate(analyst)
    messages = state["messages"]
    system_prompt = get_generate_question_prompt(goals=analyst.persona)
    question = model.invoke([SystemMessage(system_prompt)]+messages)
    return {"messages": [question]}
def search_web_1(state: InterviewState):
    search_instruction = get_search_instruction()
    structured_model = model.with_structured_output(SearchQuery)
    system_message = SystemMessage(content=search_instruction)
    structured_output = structured_model.invoke([system_message]+state.get("messages"))
    search_query = structured_output.search_query
    web_search = TavilySearch(max_results=3)
    data = web_search.invoke({"query": search_query})
    search_docs = data.get("results", data)
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}" />\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )
    return {"context": [formatted_search_docs]}
def search_web_2(state: InterviewState):
    search_instruction = get_search_instruction()
    structured_model = model.with_structured_output(SearchQuery)
    system_message = SystemMessage(content=search_instruction)
    structured_output = structured_model.invoke([system_message]+state.get("messages"))
    search_query = structured_output.search_query
    web_search = TavilySearch(max_results=3)
    data = web_search.invoke({"query": search_query})
    search_docs = data.get("results", data)
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}" />\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )
    return {"context": [formatted_search_docs]}
def generate_answer(state: InterviewState):
    context = "\n\n---\n\n".join(state["context"])
    messages = state["messages"]
    analyst = state["analyst"]
    if isinstance(analyst, dict):
        analyst = Analyst.model_validate(analyst)
    answer_instruction = get_answer_instruction(analyst.persona, context)
    system_message = SystemMessage(content=answer_instruction)
    answer = model.invoke([system_message]+messages)
    answer.name = "expert"
    return {"messages": [answer]}
def save_interview(state: InterviewState):
    messages = state["messages"]
    interview = get_buffer_string(messages)
    return {"interview": interview}
def write_section(state: InterviewState):
    context = "\n\n---\n\n".join(state["context"])
    interview = state["interview"]
    analyst = state["analyst"]
    if isinstance(analyst, dict):
        analyst = Analyst.model_validate(analyst)
    section_writer_instruction = get_section_writer_instruction(analyst.description)
    system_message = SystemMessage(content=section_writer_instruction)
    section = model.invoke([system_message]+[HumanMessage(content=f"use the web search context: {context} and the interview context: {interview} to write the section")]).content
    return {"sections": [section]}
def write_report(state: ResearchGraphState):
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    instruction = get_report_writer_instruction(topic, context=formatted_str_sections)
    report = model.invoke([SystemMessage(content=instruction)] + [HumanMessage(content="write a report based on these memos")]).content
    return {"content": report}
def write_introduction(state: ResearchGraphState):
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    instruction = get_intro_conclusion_instruction(topic, formatted_str_sections)
    introduction = model.invoke([SystemMessage(content=instruction)] + [HumanMessage(content="write the report introduction")]).content
    return {"introduction": introduction}
def write_conclusion(state: ResearchGraphState):
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    instruction = get_intro_conclusion_instruction(topic, formatted_str_sections)
    instruction = get_intro_conclusion_instruction(topic, formatted_str_sections)
    conclusion = model.invoke([SystemMessage(content=instruction)] + [HumanMessage(content="write the report conclusion")]).content
    return {"conclusion": conclusion}
def finalize_report(state: ResearchGraphState):
    content = state["content"]
    if content.startswith("## Insights"):
        content = content.strip("## Insights")
    if "## Sources" in content:
        try:
            content, sources = content.split("\n## Sources\n")
        except:
            sources = None
    else:
        sources = None
    final_report = state["introduction"] + "\n\n---\n\n" + content + "\n\n---\n\n" + state["conclusion"]
    if sources is not None:
        final_report += "\n\n## Sources\n" + sources
    return {"final_report": final_report}
