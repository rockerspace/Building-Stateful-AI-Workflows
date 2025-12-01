langgraph==0.2.57 — to build multi-step, stateful, and reactive AI workflows.
langchain-ibm==0.3.10 — to integrate IBM services (such as Watsonx) with LangChain tools.

Installing Required Libraries 
%pip install -q langgraph==0.2.57 langchain-ibm==0.3.10

Importing required libraries
from langgraph.graph import StateGraph


Using from typing import TypedDict, Optional, the AuthState class is defined as a TypedDict that specifies the structure of a dictionary representing a user's authentication state. Each key has a specific type, and all fields are optional (Optional), meaning they can either hold a value of the specified type or be None.

State Keys and Types:
username: Optional[str] - The user's username; it can be a string or None.
password: Optional[str] - The user's password; it can be a string or None.
is_authenticated: Optional[bool] - Indicates whether the user is authenticated; it can be a boolean or None.
output: Optional[str] - A message or result related to authentication; it can be a string or None.
This structure ensures that the authentication state is consistently defined and type-safe, while also accommodating scenarios where some fields may be unavailable or unused

from typing import TypedDict, Optional

class AuthState(TypedDict):
    username: Optional[str] 
    password: Optional[str]
    is_authenticated: Optional[bool]
    output: Optional[str]



Object 1: Successful Login¶
Here is an example of the AuthState  object with a successful login:

auth_state_2: AuthState = {
    "username":"",
    "password": "wrongpassword",
    "is_authenticated": False,
    "output": "Authentication failed. Please try again."
}
print(f"auth_state_2: {auth_state_2}")

Nodes: 

def input_node(state):
    print(state)
    if state.get('username', "") =="":
        state['username'] = input("What is your username?")

    password = input("Enter your password: ")

    return {"password":password}
input_node(auth_state_1)
input_node(auth_state_2)

The node is a fundamental building block of a graph that encapsulates a unit of computation or functionality. It represents a single step in a workflow or process, typically taking input, performing an action, and providing output. Each node is connected to others to define the flow of logic or data.

For your example, the validate_credentials_node would function as a node in Langraph, performing the task of validating user credentials.

The validate_credentials_node takes the current state as input and is responsible for checking the user's credentials (username and password) provided in the state. Based on the validation, it updates the state with an is_authenticated value, indicating whether the authentication was successful or not. This node ensures that the validation result is added to the state, allowing the graph to determine the next step in the workflow based on whether the authentication was successful.
def validate_credentials_node(state):
    # Extract username and password from the state
    username = state.get("username", "")
    password = state.get("password", "")

    print("Username :", username, "Password :", password)
    # Simulated credential validation
    if username == "test_user" and password == "secure_password":
        is_authenticated = True
    else:
        is_authenticated = False

    # Return the updated state with authentication result
    return {"is_authenticated": is_authenticated}

Incorrect format 

validate_credentials_node(auth_state_1)
Correct Format

auth_state_3: AuthState = {
    "username":"test_user",
    "password":  "secure_password",
    "is_authenticated": False,
    "output": "Authentication failed. Please try again."
}
print(f"auth_state_3: {auth_state_3}")

validate_credentials_node(auth_state_3)

Defining the Success Node¶

# Define the success node
def success_node(state):
    return {"output": "Authentication successful! Welcome."}

success_node(auth_state_3)

# Define the failure node
def failure_node(state):
    return {"output": "Not Successfull, please try again!"}

Defining the Router Node
def router(state):
    if state['is_authenticated']:
        return "success_node"
    else:
        return "failure_node"

Creating the Graph
To begin building the workflow, we need to create a graph that will serve as the foundation for connecting nodes and defining the application's logic. We create a new instance of StateGraph using our AuthState structure, which acts as a blueprint for the application's state. This graph will manage the flow of execution between nodes, ensuring a seamless and organized workflow.

from langgraph.graph import StateGraph
from langgraph.graph import END

# Create an instance of StateGraph with the GraphState structure
workflow = StateGraph(AuthState)
workflow

Adding Nodes to the Graph
Now, we add nodes to the graph to define the tasks and logic of the workflow. Nodes are added using the add_node method, which takes two arguments:

Node Name: A unique string identifier for the node.
Node Function: The function that will execute the logic for this node.
To gather user input for authentication, we add the input_node to the graph using the add_node method. This node prompts the user to enter their username and password if they are not already present in the state.

"InputNode": This is the unique identifier for the input node.
input_node: The function that collects the username and password from the user and updates the state accordingly.

  workflow.add_node("InputNode", input_node)

  workflow.add_node("ValidateCredential", validate_credentials_node)


Now, we add the success_node to the graph using the add_node method. This node will be triggered if the credentials are validated successfully, and it will return a success message.

  workflow.add_node("Success", success_node)
  Next, we add the failure_node to the graph using the add_node method. This node will be triggered if the credentials are invalid, returning a failure message.

  workflow.add_node("Failure", failure_node)

  To define the flow of the application after successful authentication, we create an edge between the Success Node and the END node. This edge signifies the conclusion of the authentication process, marking the successful completion of the task.

  workflow.add_edge("Success", END)

  In the case where the authentication fails, we want to allow the user to re-enter their credentials. To enable this flow, we create an edge between the Failure Node and the InputNode. This edge represents the transition back to the input phase so the user can attempt to authenticate again.
  workflow.add_edge("Failure", "InputNode")





  Building an Authentication Workflow
Authentication Use Case Example
In our authentication flow, we can introduce conditional edges that determine whether the user successfully authenticated or not. These edges are used to decide the next step based on the authentication result.

Validate Credentials Node: After validating the user credentials, the system uses a conditional edge to decide:
If is_authenticated is True, the flow moves to the Success Node.
If is_authenticated is False, the flow loops back to the InputNode so the user can try entering their credentials again.

workflow.add_conditional_edges("ValidateCredential", router, {"success_node": "Success", "failure_node": "Failure"})

EntryPoint

workflow.set_entry_point("InputNode")
set_entry_point(node): This method sets the starting point for the workflow.

node: The name of the node where the workflow will begin. In this case, "InputNode", which ensures the agent prompts the user for their credentials before proceeding with the authentication process.

Compiling the Workflow
Once all the nodes and edges are defined in the workflow, the next step is to compile it. Compiling the workflow transforms the defined nodes, edges, and logic into a ready-to-use application that can execute the defined tasks sequentially or conditionally, as per the graph's structure
app = workflow.compile()

Once the workflow is compiled, we can run it by invoking the application with the required inputs. The invoke method takes an initial state (a dictionary of input values) and starts execution from the entry point defined in the workflow.
inputs = {"username": "test_user"}
result = app.invoke(inputs)
print(result)

result['output']









