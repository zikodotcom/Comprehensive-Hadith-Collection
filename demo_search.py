"""
Quick demo to show the difference between old and new search
"""
from Model import Session, Hadith
from advanced_search import HadithSearcher


def demo_comparison():
    """
    Demonstrate the difference between simple and advanced search
    """
    print("=" * 70)
    print("🔍 Hadith Search Comparison Demo")
    print("=" * 70)
    
    searcher = HadithSearcher()
    session = Session()
    
    # Test cases that show the improvement
    test_cases = [
        {
            'query': 'صلاه',  # Without proper ending
            'description': 'Search without proper Arabic ending'
        },
        {
            'query': 'الصلاة الصيام',
            'description': 'Multi-word search'
        },
        {
            'query': 'الإيمان',  # With hamza
            'description': 'Word with hamza/alef variant'
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        query = test['query']
        desc = test['description']
        
        print(f"\n{'='*70}")
        print(f"Test {i}: {desc}")
        print(f"Query: '{query}'")
        print('='*70)
        
        # Old method: Simple LIKE search
        print("\n❌ OLD METHOD (Simple LIKE):")
        old_results = session.query(Hadith).filter(
            Hadith.text.like(f'%{query}%')
        ).limit(3).all()
        print(f"   Found: {len(old_results)} results")
        if old_results:
            print(f"   Preview: {old_results[0].text[:80]}...")
        else:
            print("   No results!")
        
        # New method: Smart search with normalization
        print("\n✅ NEW METHOD (Smart Search):")
        new_results = searcher.smart_search(query, limit=3)
        print(f"   Found: {len(new_results)} results")
        if new_results:
            print(f"   Preview: {new_results[0].text[:80]}...")
        else:
            print("   No results!")
        
        # Show improvement
        improvement = len(new_results) - len(old_results)
        if improvement > 0:
            print(f"\n💡 Improvement: +{improvement} more results found!")
        elif improvement == 0:
            print(f"\n📊 Same number of results (both methods work)")
        
        print()
    
    # Show normalization examples
    print("\n" + "="*70)
    print("🔤 Arabic Normalization Examples:")
    print("="*70)
    
    examples = [
        ('الصَّلاَةِ', 'Original with diacritics'),
        ('الصلاة', 'Without diacritics'),
        ('صلاه', 'Different ending'),
        ('أحمد', 'With همزة on Alef'),
        ('احمد', 'Without همزة'),
    ]
    
    for word, desc in examples:
        normalized = searcher.normalize_arabic(word)
        print(f"   {word:15} → {normalized:15} ({desc})")
    
    print("\n" + "="*70)
    print("✨ The new search treats all these variations as the same!")
    print("="*70)
    
    searcher.close()
    session.close()


if __name__ == "__main__":
    try:
        demo_comparison()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have hadiths in the database.")
        print("Run: python add_books.py")

