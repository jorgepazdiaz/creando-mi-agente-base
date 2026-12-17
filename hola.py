from llm import chat
 
r = chat([{"role": "qa_agent",
           "content": "¿Cual es el mejor modelo de inteligencia artificial que puedo usar en la implementacion de mis agentes de testing?"}])
print(r)


