How These Components Work Together
LangGraph combines these components into a cohesive framework:

Nodes perform actions based on their defined functionality.
States carry data that nodes use and update.
Edges ensure smooth execution by connecting nodes in a logical order.
Conditional Edges add intelligence by enabling decision-making and dynamic workflows.

Building a QA Workflow Specific to the Guided Project


In this case the context is :

This guided project is about using LangGraph, a Python library to design state-based workflows. LangGraph simplifies building complex applications by connecting modular nodes with conditional edges.

  # Define the structure of the QA state
class QAState(TypedDict):
    # 'question' stores the user's input question. It can be a string or None if not provided.
    question: Optional[str]
    
    # 'context' stores relevant context about the guided project, if the question pertains to it.
    # If the question isn't related to the project, this will be None.
    context: Optional[str]
    
    # 'answer' stores the generated response or answer. It can be None until the answer is generated.
    answer: Optional[str]

  To return an example object:


# Create an example object
qa_state_example = QAState(
    question="What is the purpose of this guided project?",
    context="This project focuses on building a chatbot using Python.",
    answer=None
)

# Print the attributes
for key, value in qa_state_example.items():
    print(f"{key}: {value}")

Output: 



def input_validation_node(state):
    # Extract the question from the state, and strip any leading or trailing spaces
    question = state.get("question", "").strip()
    
    # If the question is empty, return an error message indicating invalid input
    if not question:
        return {"valid": False, "error": "Question cannot be empty."}
    
    # If the question is valid, return valid status
    return {"valid": True}
  input_validation_node(qa_state_example)


def context_provider_node(state):
    question = state.get("question", "").lower()
    # Check if the question is related to the guided project
    if "langgraph" in question or "guided project" in question:
        context = (
            "This guided project is about using LangGraph, a Python library to design state-based workflows. "
            "LangGraph simplifies building complex applications by connecting modular nodes with conditional edges."
        )
        return {"context": context}
    # If unrelated, set context to null
    return {"context": None}

In this step, we are building a node that utilizes an LLM (Large Language Model) to answer user questions based on the provided context. If the question is unrelated to the guided project, the node handles this gracefully by returning a predefined response. This approach uses IBM's Granite 3.3 model through LangChain's ChatWatsonX interface.

from langchain_ibm import ChatWatsonx

llm = ChatWatsonx(
    model_id="ibm/granite-3-3-8b-instruct",
    url="https://us-south.ml.cloud.ibm.com",
    project_id="skills-network",
)

def llm_qa_node(state):
    # Extract the question and context from the state
    question = state.get("question", "")
    context = state.get("context", None)

    # Check for missing context and return a fallback response
    if not context:
        return {"answer": "I don't have enough context to answer your question."}

    # Construct the prompt dynamically
    prompt = f"Context: {context}\nQuestion: {question}\nAnswer the question based on the provided context."

    # Use LangChain's ChatOpenAI to get the response
    try:
        response = llm.invoke(prompt)
        return {"answer": response.content.strip()}
    except Exception as e:
        return {"answer": f"An error occurred: {str(e)}"}


Creating the QA Workflow Graph
In this step, we initialize the state-based graph for our QA workflow. We use the StateGraph class to define a graph that will handle user questions, provide context if available, and generate answers using an LLM.
qa_workflow = StateGraph(QAState)

qa_workflow.add_node("InputNode", input_validation_node)

qa_workflow.add_node("ContextNode", context_provider_node)

qa_workflow.add_node("QANode", llm_qa_node)

Now, we set the entry point for our QA workflow to the InputNode. This is the first node that will be executed when the workflow starts, ensuring that the user's input is validated before any other operations occur.
qa_workflow.set_entry_point("InputNode")

In this step, we define the connection or edge between the InputNode and the ContextNode. This means that after the user input is validated by the InputNode, the workflow will automatically transition to the ContextNode to determine whether additional context is needed for the question.
  qa_workflow.add_edge("InputNode", "ContextNode")

  Now, we define the connection or edge between the ContextNode and the QANode. Once the ContextNode has determined whether there is context available for the question, the workflow will transition to the QANode to provide the answer based on the question and the context.
qa_workflow.add_edge("ContextNode", "QANode")

Now, we define the final edge in our workflow. After the QANode has generated an answer based on the context and the user's question, we move to the END node, which represents the completion of the workflow
qa_workflow.add_edge("QANode", END)

qa_app = qa_workflow.compile()

Ask an Irrelevant Question
Now, we can invoke the compiled QA workflow by passing in an irrelevant question. The system will process this question and move through the nodes. Since the question is unrelated to the guided project, the system will provide a response indicating that it doesn't have enough context.
qa_app.invoke({"question": "What is LangGraph?"})

qa_app.invoke({"question": "What is the best guided project?"})



