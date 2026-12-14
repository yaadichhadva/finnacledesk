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

1.
Module 1 – Whenever a user asks something on the chat page, the question goes to the server which sends it to Gemini and gets the answer back. We have kept these parts separate so that it becomes easier to understand and fix things if something goes wrong.
Module 3a – Here I added a separate tool which reads the employee expense details from a file. Instead of giving AI access to all the employee data, we only give it the information it actually needs. This makes the system more safe and easier to manage.
Module 3b – Here I added an agent which decides which tool to use depending on what the user is asking. First the system checks if the question is allowed, then AI gets the required information and gives an answer. Having separate steps helps us understand what is happening in the background.
Module 6 – Here we added automatic testing whenever some changes are made and pushed on GitHub. This helps us understand if something which was working before has stopped working because of the new changes.

2.
Module 2 – Instead of AI answering based on whatever it knows, we make it go through the company handbook first. The system also checks if the rules mentioned by AI were actually found in the search. If AI makes up some rule, the system will not show it as a reference, making the answer more trustworthy.
Module 6 – We have 14 different situations where we already know what the expected output should be. Like a normal receipt which follows the rules should get approved but a suspicious one should go to the manager. We compare the actual output with the expected output to see if everything is working properly.

3.
Module 3a – AI is not allowed to see the expense claims of some other employee. The system itself tells the tool which employee is asking, so AI cannot decide whose information it wants to access.
Module 3b – Before the question even goes to AI, the system checks if any other employee's ID is mentioned in it. If yes, it blocks the question directly. We have also kept a maximum limit of 4 AI calls so that it doesn't keep running in a loop.
Module 4 – AI is only responsible for reading the receipt and getting the details from it. The actual decision is taken by the code based on company rules. So even if someone writes some instructions on the receipt to trick AI into approving it, the system will not automatically approve it based on those instructions.
Module 5 – AI cannot take decisions for claims which require the manager's approval. These claims are sent to the manager who can either approve or reject them. The system also checks if someone has tried to change anything in the approval link.

4. 
Module 1 – If Gemini fails to respond, the system doesn't directly give up. It waits for 1 second and tries again, and if it fails again it waits for 2 seconds. It tries maximum 3 times and after that it gives a simple error message instead of crashing the application.

5. 
Module 1 – We send the user's question along with some instructions to Gemini so it understands what it has to do. The data we are using is all made up and not actual confidential company data. We also keep the API keys separately in a private file so they don't get uploaded on GitHub.
Module 3a – We only fetch the details of the employee who is asking, like how much they spent, when they spent it and whether their claim was approved or not. There is no need to share the information of other employees. Also the employee details we are using are fictional.

6.
Module 2 – The system tries to understand the meaning of what the user is asking instead of just matching the exact words. Based on that it finds the most relevant information from the handbook. It also keeps track of the rules it found so that it can easily check if AI is referring to an actual rule from the search or not.
Module 3b – The system works in a series of connected steps. If AI needs some more information, it uses a tool and then comes back with that information to give an answer. We also compare the employee ID mentioned in the question with the actual employee who is asking to avoid sharing someone else's details.
Module 4 – We keep the company expense limits in a separate file, so if some limit changes we don't have to change the code every time. We also keep a collection of the vendor names and dates of previous claims together. This makes it easier and faster to check if the same expense was already claimed before.
Module 5 – The system keeps track of whether a claim is still waiting, approved or rejected. Once a decision is taken, clicking on the link again will not change anything. There is also a security check in the link which helps the system identify if someone has tried to modify it.

7.
Module 1 – The cost mainly depends on how much information we send to Gemini and how much it gives back. Below the answer we can see the number of tokens used and the time it took to give the response.
Module 3b – Sometimes AI needs to make more than one call to answer a single question. Like first it decides which tool to use and then it makes another call to give the answer after getting the information. This can increase the cost and time, which is why we have kept a maximum limit of 4 calls.
Module 4 – Here we only use AI for reading the receipt and not for checking every expense rule. The remaining work is done by normal Python code. This helps reduce unnecessary AI calls and also saves some time and cost.
Module 6 – Instead of calling Gemini again and again while testing, we use the answers which were already recorded before. This way we can keep testing without spending money on new API calls. We also get to know the tokens used, estimated cost, response time and how often AI made up information in the recorded answers.

8.
Module 1 - I worked on connecting the application with Gemini with the help of Kiro. I went through the requirements, understood the code and checked if everything was working properly. The basic chat page and server were already given to us.
Module 3a – Here I worked on building a tool which gets the expense details of an employee. I understood the requirements and went through the code given by Kiro. The main thing I had to check was whether it was showing only the details of the right employee.
Module 3b – Here I worked on two things, one which checks if the question is allowed and another which helps AI decide which tool to use. I understood how AI moves from one step to another and how we can put some restrictions on what it can access and do.
Module 4 – I worked on the part which decides what should happen to an expense claim. There were mainly 3 things to check, the meal limit, the 30 days deadline and whether the expense was already claimed. I understood why we should not completely depend on AI for decisions especially when money is involved.
Module 5 – Here I worked on creating and checking the links given to the manager for approval and rejection. I also worked on making sure that once a decision is taken it doesn't change if someone clicks the link again. This helped me understand why we still need human involvement in certain AI systems.
Module 6 – I added two more testing situations with the help of Kiro. One was for a normal meal receipt and another was for a receipt which had some hidden instructions for AI. I understood how automatic testing helps us find problems whenever we make some new changes in the application.
