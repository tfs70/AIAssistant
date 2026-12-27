import importlib.metadata
from module.mem0_memory_module import _new_memory, delete_user_memories

USER_ID = "MEM0_THINK_FALSE_PROBE"
MESSAGE = (
    "My name is Niloofar. "
    "My employee code is NOVA-6382. "
    "Please remember both facts."
)

print("Ollama Python SDK:", importlib.metadata.version("ollama"))

memory = _new_memory()
original_chat = memory.llm.client.chat

def traced_chat(*args, **kwargs):
    kwargs["think"] = False

    response = original_chat(*args, **kwargs)

    data = response.model_dump()
    message = data.get("message", {})

    print("\n========== THINK FALSE RESPONSE ==========")
    print("Content:", repr(message.get("content")))
    print("Thinking:", repr(message.get("thinking")))
    print("Done reason:", data.get("done_reason"))
    print("Generated tokens:", data.get("eval_count"))
    print("==========================================")

    return response

memory.llm.client.chat = traced_chat

try:
    delete_user_memories(USER_ID)

    result = memory.add(
        MESSAGE,
        user_id=USER_ID,
        metadata={"source": "think_false_probe"},
        infer=True,
    )

    print("\nADD RESULT:", repr(result))
    print("\nSTORED MEMORIES:", repr(
        memory.get_all(filters={"user_id": USER_ID})
    ))

finally:
    delete_user_memories(USER_ID)
