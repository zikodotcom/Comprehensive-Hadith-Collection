"""
Demo script to show search term highlighting
"""
import sys
import io
from advanced_search import HadithSearcher

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def demo_highlighting():
    """Demonstrate the highlighting feature"""
    print("=" * 70)
    print("Hadith Search with Highlighting Demo")
    print("=" * 70)
    
    searcher = HadithSearcher()
    
    # Test queries
    test_queries = [
        "الصلاة",
        "رسول الله",
        "الصيام الصلاة",
    ]
    
    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"Query: '{query}'")
        print('='*70)
        
        # Search
        hadiths = searcher.smart_search(query, limit=1)
        
        if hadiths:
            hadith = hadiths[0]
            
            # Show original (without highlighting)
            print("\nOriginal text (first 200 chars):")
            print("-" * 70)
            original = hadith.text[:200] + "..." if len(hadith.text) > 200 else hadith.text
            print(original)
            
            # Show with highlighting (HTML format)
            print("\nWith highlighting (HTML):")
            print("-" * 70)
            highlighted = searcher.highlight_matches(hadith.text, query)
            # Show first 300 chars of highlighted version
            highlighted_preview = highlighted[:300] + "..." if len(highlighted) > 300 else highlighted
            print(highlighted_preview)
            
            # Show what it would look like in Telegram (simulate bold)
            print("\nHow it looks in Telegram:")
            print("-" * 70)
            # Replace HTML tags with visual markers
            visual = highlighted[:300]
            visual = visual.replace('<b>', '**').replace('</b>', '**')
            if len(highlighted) > 300:
                visual += "..."
            print(visual)
        else:
            print("\nNo results found!")
    
    print("\n" + "=" * 70)
    print("Key Features:")
    print("=" * 70)
    print("- Search terms are highlighted in BOLD")
    print("- Works with Arabic normalization (ignores diacritics)")
    print("- Highlights all occurrences of search terms")
    print("- Works with multiple search words")
    print("- HTML-safe (escapes special characters)")
    print("\n" + "=" * 70)
    
    searcher.close()


def test_highlighting_edge_cases():
    """Test edge cases for highlighting"""
    print("\n\n" + "=" * 70)
    print("Testing Edge Cases")
    print("=" * 70)
    
    searcher = HadithSearcher()
    
    # Test cases
    test_cases = [
        {
            'text': 'الصَّلاَةِ مهمة جداً. الصلاة هي عمود الدين.',
            'query': 'الصلاة',
            'desc': 'Multiple occurrences with diacritics'
        },
        {
            'text': 'قال رسول الله صلى الله عليه وسلم',
            'query': 'رسول الله',
            'desc': 'Multi-word search'
        },
        {
            'text': 'أحمد و إبراهيم و آدم',
            'query': 'احمد',
            'desc': 'Alef variants (أ إ آ)'
        },
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {case['desc']}")
        print("-" * 70)
        print(f"Text: {case['text']}")
        print(f"Query: {case['query']}")
        
        highlighted = searcher.highlight_matches(case['text'], case['query'])
        visual = highlighted.replace('<b>', '**').replace('</b>', '**')
        
        print(f"Result: {visual}")
    
    searcher.close()
    
    print("\n" + "=" * 70)
    print("All tests completed!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        demo_highlighting()
        test_highlighting_edge_cases()
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure you have hadiths in the database.")
        print("Run: python add_books.py")

