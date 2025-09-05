from app.utils.chunking import simple_chunk

def test_simple_chunk():
    text = "a" * 1000
    chunks = simple_chunk(text, 200, 50)
    assert len(chunks) >= 5
    assert all(len(c) <= 200 for c in chunks)
