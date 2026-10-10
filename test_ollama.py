import ollama

MODEL_NAME = "llama3.2:3b"

response = ollama.chat(
    model=MODEL_NAME,
    messages=[
        {
            "role": "user",
            "content": "Explain government schemes in simple Hindi."
        }
    ]
)

print("\nAI Response:\n")
print(response["message"]["content"])