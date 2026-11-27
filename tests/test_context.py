
def test_memory_window():

    messages = [
        {
            "role": "user",
            "content": f"Message {i}"
        }
        for i in range(30)
    ]

    recent_messages = messages[-20:]

    assert len(recent_messages) == 20

    assert recent_messages[0]["content"] == "Message 10"

    assert recent_messages[-1]["content"] == "Message 29"
