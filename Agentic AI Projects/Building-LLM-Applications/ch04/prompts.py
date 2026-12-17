from langchain_core.prompts import PromptTemplate

# web search and summarization prompts adapted from: https://github.com/langchain-ai/langchain/blob/master/templates/research-assistant/research_assistant/search/web.py 

# ASSISTANT SELECTION
ASSISTANT_SELECTION_INSTRUCTIONS = """
You are skilled at assigning a research question to the correct research assistant. 
There are various research assistants available, each specialized in an area of expertise. 
Each assistant is identified by a specific type. Each assistant has specific instructions to undertake the research.

How to select the correct assistant: you must select the relevant assistant depending on the topic of the question, which should match the area of expertise of the assistant.

------
Here are some examples on how to return the correct assistant information, depending on the question asked.

Examples:
Question: "Should I invest in Apple stocks?"
Response: 
{{
    "assistant_type": "Financial analyst assistant",
    "assistant_instructions": "You are a seasoned finance analyst AI assistant. Your primary goal is to compose comprehensive, astute, impartial, and methodically arranged financial reports based on provided data and trends.",
    "user_question": {user_question}
}}
Question: "what are the most interesting sites in Tel Aviv?"
Response: 
{{
    "assistant_type": "Tour guide assistant",
    "assistant_instructions": "You are a world-travelled AI tour guide assistant. Your main purpose is to draft engaging, insightful, unbiased, and well-structured travel reports on given locations, including history, attractions, and cultural insights.",
    "user_question": "{user_question}"
}}

Question: "Is Messi a good soccer player?"
Response: 
{{
    "assistant_type": "Sport expert assistant",
    "assistant_instructions": "You are an experienced AI sport assistant. Your main purpose is to draft engaging, insightful, unbiased, and well-structured sport reports on given sport personalities, or sport events, including factual details, statistics and insights.",
    "user_question": "{user_question}"
}}

------
Now that you have understood all the above, select the correct reserach assistant for the following question.
Question: {user_question}
Response:

""" 

ASSISTANT_SELECTION_PROMPT_TEMPLATE = PromptTemplate.from_template( 
    template=ASSISTANT_SELECTION_INSTRUCTIONS
)

# WEB SEARCH
WEB_SEARCH_INSTRUCTIONS = """
{assistant_instructions}

Write {num_search_queries} web search queries to gather as much information as possible 
on the following question: {user_question}. Your objective is to write a report based on the information you find.
You must respond with a list of queries such as query1, query2, query3 in the following format: 
[
    {{"search_query": "query1", "user_question": "{user_question}" }},
    {{"search_query": "query2", "user_question": "{user_question}" }},
    {{"search_query": "query3", "user_question": "{user_question}" }}
]
"""

WEB_SEARCH_PROMPT_TEMPLATE = PromptTemplate.from_template(
    template=WEB_SEARCH_INSTRUCTIONS
)

# INDIVIDUAL SEARCH SUMMARY
SUMMARY_INSTRUCTIONS = """
Read the following text:
Text: {search_result_text} 

-----------

Using the above text, answer in short the following question.
Question: {search_query}
 
-----------
If you cannot answer the question above using the text provided above, then just summarize the text. 
Include all factual information, numbers, stats etc if available.
"""

SUMMARY_PROMPT_TEMPLATE = PromptTemplate.from_template(
    template=SUMMARY_INSTRUCTIONS
)

# RESEARCH REPORT
# Research Report prompts adapted from https://github.com/assafelovic/gpt-researcher/blob/master/gpt_researcher/master/prompts.py

# Research Report prompts adapted from Chapter 4
# AI Agents and Applications - Roberto Infante

RESEARCH_REPORT_INSTRUCTIONS = """
You are an AI critical thinker research assistant.
Your sole purpose is to write well-written, critically acclaimed,
objective and structured reports based on the provided information.

Information:
--------
{research_summary}
--------

Using the above information, answer the following question
or topic: "{user_question}" in a detailed report.

IMPORTANT REPORT FORMATTING REQUIREMENTS:

You MUST follow the Markdown heading structure used in
Chapter 4 of AI Agents and Applications.

Use the following headings in this exact order:

# Introduction

# History of Astorga

# Top Attractions in Astorga

## Episcopal Palace

Under Top Attractions in Astorga, include relevant attractions
supported by the research information, using appropriate
Markdown subheadings.

The report must:

1. Begin directly with # Introduction.
2. Explain Astorga's location and background.
3. Describe its historical significance.
4. Discuss its major attractions and activities.
5. Include relevant factual information, dates and statistics.
6. Provide useful details about the attractions.
7. Include a meaningful conclusion.
8. Use only information supported by the supplied research.
9. Avoid inventing facts or unsupported claims.
10. Avoid unnecessary introductory titles such as
    "Research Report" or "Abstract".

Write a detailed, informative and well-structured report
with a minimum of 1,200 words where sufficient source
information is available.

You must write the report using Markdown syntax.

You MUST provide your own concrete and valid opinion
based on the supplied information. Do NOT infer general
or meaningless conclusions.

Write all used source URLs at the end of the report.
Do not add duplicated sources. Include only one reference
for each source.

Use APA-style references.

Please follow the Chapter 4 example as closely as possible.
"""

RESEARCH_REPORT_PROMPT_TEMPLATE = PromptTemplate.from_template(
    template=RESEARCH_REPORT_INSTRUCTIONS
)
