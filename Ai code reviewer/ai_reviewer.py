import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if GROQ_API_KEY:
    client = Groq(api_key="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")
else:
    client = None


def get_ai_review(code, language):

    if not client:
        return {
            "success": False,
            "review": "",
            "error": "Groq API key is not configured."
        }

    prompt = f"""
You are an expert software engineer and professional code reviewer.

The programming language is: {language}

Review the following {language} code:

--------------------------------------------------
{code}
--------------------------------------------------

Analyze the code carefully.

Your review must contain these sections:

## SUMMARY

Explain what the program does in simple language.

## BUGS

Find syntax, logical, runtime, or other possible bugs.

If there are no major bugs, say:
"No major bugs found."

## SECURITY

Find security vulnerabilities or unsafe practices.

If there are no major security issues, say:
"No major security issues found."

## PERFORMANCE

Find performance problems and optimization opportunities.

If there are no major performance issues, say:
"No major performance issues found."

## CODE QUALITY

Review:

- readability
- naming
- structure
- maintainability
- best practices
- error handling

## SUGGESTIONS

Give practical suggestions to improve the code.

## IMPROVED CODE

Provide a corrected and improved version of the code.

IMPORTANT:
Keep the improved code in a Markdown code block using the correct
language.

## EXPLANATION

Explain the important changes made to the improved code.

Keep the entire response beginner-friendly.
"""

    try:

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert programmer who reviews "
                        "Python, JavaScript, C, C++, and Java code."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2
        )

        review = response.choices[0].message.content

        return {
            "success": True,
            "review": review,
            "error": ""
        }

    except Exception as e:

        return {
            "success": False,
            "review": "",
            "error": str(e)
        }