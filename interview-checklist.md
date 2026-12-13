# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1- When a user asks a question on the chat page, the server receives it and passes it to the handle() function in handler.py. This function calls Gemini through call_gemini() in gemini_client.py and returns the answer to the user. Keeping these parts separate makes the application easier to understand, test and fix. Module 3a- Here, I added a separate tool that reads employee expense claims from a CSV file. it keeps this tool separate and then AI requests information without having direct access to all employee records which makes the system safer and more manageable. Module 3b- I added an AI agent that decides which tool to use depending on the user's question. The system first checks whether the question is allowed, then the AI selects a suitable tool, gets the required information and gives an answer. Keeping these steps separate makes it easier to understand what the AI is doing and identify where something goes wrong.
2. Module 2- Instead of allowing the AI to answer from its own knowledge, we make it search the company handbook first. The found rule function checks whether the rules mentioned by the AI were actually found during the search. Lets say, if the AI mentions FIN-099, which does not exist in the handbook, then  the system removes it from the sources which makes the answer more trustworthy.
3. Module 3a- The AI is not allowed to access the expense claims of another employee. There is a function that gets the employee's identity directly from the system, so the AI cannot choose or change whose claims are retrieved. Module 3b- The AI is not allowed to access another employee's information. Before the question even reaches the AI, the guard checks whether it contains someone else's employee ID and blocks it if it does. We also limit the AI to a maximum of 4 calls per question so that it doesn't keep running unnecessarily.
4. Module 1- The system tries to connect to Gemini a maximum of three times. It waits for one second after the first failure and two seconds after the second failure. If all three attempts fail, it displays a friendly error message instead of crashing.
5. Module 1- The user's question and system instructions are sent to Gemini. We use fictional company data instead of real confidential information. The API keys are stored securely in the .env file and are not shared with the model or uploaded to GitHub. Module 3a- We only fetch the expense details of the employee who is asking, such as how much they spent, when they spent it and whether their claim was approved. There is no need to share other employees' details. We also use made-up employee data so that no real personal information is exposed.
6. Module 2- The system compares the meaning of the users question with the information in the handbook and selects the most relevant rules. This helps it find the right information even when the user asks a question using different words. It also keeps a collection of the rule IDs found during the search, so it can quickly check whether the AI is referring to an actual rule without having to search the entire handbook again. Module 3b- The system follows a series of connected steps where the AI decides whether it needs more information or is ready to give an answer. If it needs information, it uses a tool and then goes back to the AI with the result. We also check for employee IDs in the question and compare them with the current employee's ID to prevent unauthorized access.
7. Module 1- The cost of an answer depends on the number of input and output tokens used by Gemini. The application displays the actual token count and response time, including any retries. Module 3b- Unlike the earlier modules, the AI may need to make multiple calls to answer a single question. For example, it can make one call to decide which tool to use and another call after receiving the information. More calls mean more tokens, time and potentially higher costs, which is why we have set a maximum limit of 4 AI calls.
8. Module 1- I built the call_gemini() function in gemini_client.py with the help of Kiro. I worked through the requirements, planning, coding and testing stages to make sure the function worked correctly. The chat page and server were already provided, and I saved my contribution using Git and GitHub. Module 3a- I built a tool called get_my_expense_claims with the help of Kiro. I went through the requirements, understood how the tool should work and reviewed the code generated by Kiro. I also checked whether it was showing the right employee's claims without revealing anyone else's information. Module 3b- I built two main parts with the help of Kiro: one that checks whether a question is allowed and another that helps the AI decide which tool to use. I went through the requirements and reviewed the code to understand how the AI moves between different steps and how the system prevents it from accessing someone else's information.
