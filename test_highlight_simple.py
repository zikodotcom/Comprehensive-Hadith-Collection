"""
Simple test for highlighting functionality
"""
import sys
import io
from advanced_search import HadithSearcher

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def test_simple():
    """Test highlighting with simple examples"""
    searcher = HadithSearcher()
    
    print("=" * 70)
    print("Testing Search Highlighting")
    print("=" * 70)
    
    # Test 1: Simple match
    print("\nTest 1: Simple exact match")
    print("-" * 70)
    text1 = "قال رسول الله صلى الله عليه وسلم في الصلاة"
    query1 = "الصلاة"
    result1 = searcher.highlight_matches(text1, query1)
    print(f"Text: {text1}")
    print(f"Query: {query1}")
    print(f"HTML: {result1}")
    print(f"Visual: {result1.replace('<b>', '**').replace('</b>', '**')}")
    
    # Test 2: Match with diacritics
    print("\nTest 2: Match with diacritics")
    print("-" * 70)
    text2 = "الصَّلاَةِ فريضة على كل مسلم"
    query2 = "الصلاة"
    result2 = searcher.highlight_matches(text2, query2)
    print(f"Text: {text2}")
    print(f"Query: {query2}")
    print(f"HTML: {result2}")
    print(f"Visual: {result2.replace('<b>', '**').replace('</b>', '**')}")
    
    # Test 3: Multiple words
    print("\nTest 3: Multiple search words")
    print("-" * 70)
    text3 = "الصلاة والصيام من أركان الإسلام"
    query3 = "الصلاة الصيام"
    result3 = searcher.highlight_matches(text3, query3)
    print(f"Text: {text3}")
    print(f"Query: {query3}")
    print(f"HTML: {result3}")
    print(f"Visual: {result3.replace('<b>', '**').replace('</b>', '**')}")
    
    # Test 4: Alef variants
    print("\nTest 4: Alef variants")
    print("-" * 70)
    text4 = "إِنَّ أَحْمَد وإبراهيم وآدم"
    query4 = "احمد"
    result4 = searcher.highlight_matches(text4, query4)
    print(f"Text: {text4}")
    print(f"Query: {query4}")
    print(f"HTML: {result4}")
    print(f"Visual: {result4.replace('<b>', '**').replace('</b>', '**')}")
    
    print("\n" + "=" * 70)
    print("Test with real database:")
    print("=" * 70)
    
    # Test with real hadith
    hadiths = searcher.smart_search("الصلاة", limit=1)
    if hadiths:
        hadith = hadiths[0]
        print(f"\nBook: {hadith.book.name}")
        print("-" * 70)
        
        # Show first 200 chars of original
        original = hadith.text[:200]
        print(f"Original: {original}...")
        
        # Show highlighted version
        highlighted = searcher.highlight_matches(hadith.text[:200], "الصلاة")
        visual = highlighted.replace('<b>', '**').replace('</b>', '**')
        print(f"\nHighlighted: {visual}...")
        
        # Check if it contains bold tags
        if '<b>' in highlighted:
            print("\n✅ Highlighting is working!")
        else:
            print("\n❌ No highlighting found!")
    else:
        print("\n❌ No hadiths found in database")
    
    searcher.close()
    print("\n" + "=" * 70)


if __name__ == "__main__":
    try:
        test_simple()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

