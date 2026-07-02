import json
from g4f.client import Client
from prompts import PROMPT

client = Client()

def analyze_resume(resume_text, job_role):

    prompt_content = f"""
{PROMPT}

Job Role:
{job_role}

Resume:
{resume_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": prompt_content}
        ],
        response_format={"type": "json_object"}
    )

    raw_text = response.choices[0].message.content

    return json.loads(raw_text)