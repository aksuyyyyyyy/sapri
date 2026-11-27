
from sapri.database.db import (
    init_db,
    create_conversation,
    add_message,
    rename_conversation,
    get_conversation,
    delete_conversation,
    search_conversations,
    get_conversation_summary,
    update_conversation_summary,
    get_summary_state,
)


# =====================================
# TEST CONVERSATION SUMMARY
# =====================================

def test_conversation_summary():
    init_db()

    conversation_id = create_conversation(
        "Testing Conversation Summary"
    )

    # Cek kondisi awal
    state = get_summary_state(conversation_id)

    assert state["summary"] == ""
    assert state["summary_message_id"] == 0

    # Simpan summary beserta ID pesan terakhir
    success = update_conversation_summary(
        conversation_id,
        "User sedang mempelajari CNN untuk klasifikasi Mpox.",
        10
    )

    assert success is True

    # Cek summary berhasil tersimpan
    state = get_summary_state(conversation_id)

    assert state["summary"] == (
        "User sedang mempelajari CNN untuk klasifikasi Mpox."
    )
    assert state["summary_message_id"] == 10


# =====================================
# TEST CONVERSATION MANAGEMENT
# =====================================

def test_conversation_management():
    init_db()

    conversation_id = create_conversation(
        "Old Conversation"
    )

    renamed = rename_conversation(
        conversation_id,
        "Belajar CNN"
    )

    assert renamed is True

    conversation = get_conversation(conversation_id)

    assert conversation["title"] == "Belajar CNN"

    deleted = delete_conversation(conversation_id)

    assert deleted is True

    conversation = get_conversation(conversation_id)

    assert conversation is None


# =====================================
# TEST CONVERSATION SEARCH
# =====================================

def test_search_conversations():
    init_db()

    conversation_id = create_conversation(
        "Testing Search Machine Learning"
    )

    add_message(
        conversation_id,
        "user",
        "Saya ingin belajar machine learning."
    )

    title_results = search_conversations(
        "Testing Search Machine Learning"
    )

    assert any(
        item["id"] == conversation_id
        for item in title_results
    )

    message_results = search_conversations(
        "machine learning"
    )

    assert any(
        item["id"] == conversation_id
        for item in message_results
    )

    empty_results = search_conversations("")

    assert empty_results == []
