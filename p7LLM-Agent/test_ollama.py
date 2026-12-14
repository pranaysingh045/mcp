from ollama import chat


response = chat(
    model="llama3.2",
    messages=[
        {
            "role": "user",
            "content": "What is 10 + 20?"
        }
    ]
)

print(response.message.content)