from langchain_core.messages import HumanMessage, SystemMessage, get_buffer_string
from langchain_tavily import TavilySearch

from deep_research_agent.llm import model
from deep_research_agent.prompts.interview import (
    get_answer_instruction,
    get_generate_question_prompt,
    get_search_instruction,
    get_section_writer_instruction,
)
from deep_research_agent.schemas import Analyst, SearchQuery
from deep_research_agent.state import InterviewState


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
