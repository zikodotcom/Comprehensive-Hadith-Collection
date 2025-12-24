"""
Test highlighting with real database search
"""
import sys
import io
from advanced_search import HadithSearcher

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def test_real():
    """Test with real database"""
    searcher = HadithSearcher()
    
    query = "الصلاة"
    print(f"Searching for: {query}")
    print("=" * 70)
    
    hadiths = searcher.smart_search(query, limit=1)
    
    if hadiths:
        hadith = hadiths[0]
        print(f"\nFound hadith from: {hadith.book.name}")
        print("-" * 70)
        
        # Show full first 300 chars
        text = hadith.text[:300]
        print(f"Text (first 300 chars):\n{text}...")
        
        # Check if query is in text
        normalized_text = searcher.normalize_arabic(text).lower()
        normalized_query = searcher.normalize_arabic(query).lower()
        
        print(f"\nNormalized query: {normalized_query}")
        print(f"Query in text? {normalized_query in searcher.normalize_arabic(hadith.text).lower()}")
        
        # Highlight
        highlighted = searcher.highlight_matches(text, query)
        print(f"\nHighlighted HTML:\n{highlighted}...")
        
        # Visual
        visual = highlighted.replace('<b>', '**').replace('</b>', '**')
        print(f"\nVisual:\n{visual}...")
        
        # Check
        if '<b>' in highlighted:
            print("\n✅ SUCCESS: Highlighting found!")
        else:
            print("\n❌ FAIL: No highlighting!")
            
            # Debug: Try to find where the word is
            print("\nDebug: Searching for word manually...")
            full_normalized = searcher.normalize_arabic(hadith.text).lower()
            pos = full_normalized.find(normalized_query)
            if pos != -1:
                print(f"Word found at position {pos} in full text")
                print(f"Context: ...{hadith.text[max(0,pos-20):pos+len(query)+20]}...")
            else:
                print("Word not found in full text either!")
    else:
        print("\n❌ No hadiths found")
    
    searcher.close()


if __name__ == "__main__":
    try:
        test_real()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

