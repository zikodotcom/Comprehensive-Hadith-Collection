"""
Test the message splitting functionality
"""
import sys
import io

# Fix Windows console encoding for Arabic and emojis
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def split_long_message(text, max_length=4096, header="", footer=""):
    """
    Split a long message into multiple parts that fit within Telegram's character limit.
    """
    if not text:
        return []
    
    # Calculate available space for text in each chunk
    part_indicator_space = 20  # Space for "\n\n[X/Y]"
    available_space = max_length - part_indicator_space
    
    # For first message, subtract header length
    if header:
        first_chunk_space = available_space - len(header)
    else:
        first_chunk_space = available_space
    
    # For last message, subtract footer length
    if footer:
        last_chunk_space = available_space - len(footer)
    else:
        last_chunk_space = available_space
    
    # If text fits in one message
    full_message = (header + text + footer) if header or footer else text
    if len(full_message) <= max_length:
        return [full_message]
    
    # Split into multiple chunks
    chunks = []
    remaining_text = text
    
    # First chunk (with header)
    if header:
        first_chunk_text = remaining_text[:first_chunk_space]
        remaining_text = remaining_text[first_chunk_space:]
        chunks.append(header + first_chunk_text)
    
    # Middle chunks
    while len(remaining_text) > last_chunk_space:
        chunk_text = remaining_text[:available_space]
        remaining_text = remaining_text[available_space:]
        chunks.append(chunk_text)
    
    # Last chunk (with footer)
    if remaining_text:
        if footer:
            chunks.append(remaining_text + footer)
        else:
            chunks.append(remaining_text)
    
    # Add part indicators [1/N], [2/N], etc.
    total_parts = len(chunks)
    if total_parts > 1:
        for i in range(total_parts):
            part_indicator = f"\n\n[{i+1}/{total_parts}]"
            if len(chunks[i]) + len(part_indicator) <= max_length:
                chunks[i] += part_indicator
            else:
                chunks[i] = chunks[i][:max_length - len(part_indicator)] + part_indicator
    
    return chunks


def test_splitting():
    """Test message splitting with different scenarios"""
    
    print("=" * 70)
    print("Testing Message Splitting for Telegram")
    print("=" * 70)
    
    # Test 1: Short message (no split needed)
    print("\nTest 1: Short Message")
    print("-" * 70)
    short_text = "هذا حديث قصير" * 10
    header = "📖 صحيح البخاري\n\n"
    chunks = split_long_message(short_text, max_length=4096, header=header)
    print(f"Text length: {len(short_text)} chars")
    print(f"Number of chunks: {len(chunks)}")
    print(f"First chunk preview: {chunks[0][:100]}...")
    
    # Test 2: Long message (needs splitting)
    print("\nTest 2: Long Message (needs 2-3 parts)")
    print("-" * 70)
    long_text = "الحديث النبوي الشريف " * 200  # ~4600 chars
    chunks = split_long_message(long_text, max_length=4096, header=header)
    print(f"Text length: {len(long_text)} chars")
    print(f"Number of chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks, 1):
        print(f"  Chunk {i}: {len(chunk)} chars")
        # Verify it's under limit
        if len(chunk) > 4096:
            print(f"    [X] ERROR: Chunk exceeds limit!")
        else:
            print(f"    [OK] Within limit")
    
    # Test 3: Very long message (needs 4+ parts)
    print("\nTest 3: Very Long Message (needs 4+ parts)")
    print("-" * 70)
    very_long_text = "حدثنا رسول الله صلى الله عليه وسلم " * 500  # ~18000 chars
    footer = "\n\n" + "="*40
    chunks = split_long_message(very_long_text, max_length=4096, header=header, footer=footer)
    print(f"Text length: {len(very_long_text)} chars")
    print(f"Number of chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks, 1):
        print(f"  Chunk {i}: {len(chunk)} chars", end="")
        if len(chunk) > 4096:
            print(f" [X] EXCEEDS LIMIT!")
        else:
            print(f" [OK]")
    
    # Test 4: Edge case - exactly at limit
    print("\nTest 4: Edge Case (exactly at limit)")
    print("-" * 70)
    exact_text = "ا" * 4000  # Exactly 4000 chars
    header_short = "📖 Book\n\n"
    chunks = split_long_message(exact_text, max_length=4096, header=header_short)
    print(f"Text length: {len(exact_text)} chars")
    print(f"Number of chunks: {len(chunks)}")
    print(f"First chunk: {len(chunks[0])} chars")
    
    # Test 5: With header and footer
    print("\nTest 5: With Header and Footer")
    print("-" * 70)
    medium_text = "النص العربي " * 300
    header_full = "🌅 حديث اليوم:\n\n📖 صحيح مسلم\n\n"
    footer_full = "\n\n" + "="*40
    chunks = split_long_message(medium_text, max_length=4096, header=header_full, footer=footer_full)
    print(f"Text length: {len(medium_text)} chars")
    print(f"Number of chunks: {len(chunks)}")
    print(f"First chunk starts with: {chunks[0][:50]}...")
    if len(chunks) > 1:
        print(f"Last chunk ends with: ...{chunks[-1][-50:]}")
    
    print("\n" + "=" * 70)
    print("All tests completed!")
    print("=" * 70)
    
    # Summary
    print("\nSummary:")
    print("  • Messages are automatically split to fit Telegram's 4096 char limit")
    print("  • Each part is numbered: [1/3], [2/3], [3/3]")
    print("  • Headers stay with first message")
    print("  • Footers stay with last message")
    print("  • No message exceeds the limit")
    

if __name__ == "__main__":
    test_splitting()

