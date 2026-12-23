from langgraph.graph import END, START, StateGraph

from utils.edges import route_messages
from utils.nodes import generate_answer, generate_question, save_interview, search_web_1, search_web_2, write_section
from utils.states import InterviewState


interview_builder = StateGraph(InterviewState)

interview_builder.add_node("generate_question", generate_question)
interview_builder.add_node("search_web_1", search_web_1)
interview_builder.add_node("search_web_2", search_web_2)
interview_builder.add_node("generate_answer", generate_answer)
interview_builder.add_node("save_interview", save_interview)
interview_builder.add_node("write_section", write_section)

interview_builder.add_edge(START, "generate_question")
interview_builder.add_edge("generate_question", "search_web_1")
interview_builder.add_edge("generate_question", "search_web_2")
interview_builder.add_edge("search_web_1", "generate_answer")
interview_builder.add_edge("search_web_2", "generate_answer")
interview_builder.add_conditional_edges("generate_answer", route_messages, ["generate_question", "save_interview"])
interview_builder.add_edge("save_interview", "write_section")
interview_builder.add_edge("write_section", END)

question_answer_graph = interview_builder.compile()
