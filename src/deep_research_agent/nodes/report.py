from langchain_core.messages import HumanMessage, SystemMessage

from deep_research_agent.llm import model
from deep_research_agent.prompts.report import get_intro_conclusion_instruction, get_report_writer_instruction
from deep_research_agent.state import ResearchGraphState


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
        content = content.removeprefix("## Insights")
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
