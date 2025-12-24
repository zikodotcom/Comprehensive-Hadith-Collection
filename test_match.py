"""
Test the matching directly
"""
import sys
import io
from advanced_search import HadithSearcher

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

searcher = HadithSearcher()

# The actual text from database
text = "فَسَأَلَهُ عَنْ وَقْتِ صَلَاةِ الصُّبْحِ"

# Test different queries
queries = [
    "صلاة",      # Without ال
    "الصلاة",    # With ال
]

for query in queries:
    print(f"\nQuery: '{query}'")
    print(f"Normalized: '{searcher.normalize_arabic(query)}'")
    
    highlighted = searcher.highlight_matches(text, query)
    visual = highlighted.replace('<b>', '**').replace('</b>', '**')
    
    print(f"Result: {visual}")
    print(f"Has highlighting: {'✅' if '<b>' in highlighted else '❌'}")
    
searcher.close()

