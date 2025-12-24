"""
Advanced search functionality for Arabic hadiths
"""
from Model import Book, Hadith, Session
import re
import unicodedata
import html


class HadithSearcher:
    """Advanced search for hadiths with Arabic text support"""
    
    def __init__(self):
        self.session = Session()
    
    def normalize_arabic(self, text):
        """
        Normalize Arabic text by:
        - Removing diacritics (tashkeel)
        - Normalizing Alef variants
        - Normalizing other Arabic letter variants
        """
        if not text:
            return ""
        
        # Remove diacritics (tashkeel)
        arabic_diacritics = re.compile(r'[\u064B-\u065F\u0670]')
        text = arabic_diacritics.sub('', text)
        
        # Normalize Alef variants: أ إ آ => ا
        text = text.replace('أ', 'ا')
        text = text.replace('إ', 'ا')
        text = text.replace('آ', 'ا')
        text = text.replace('ٱ', 'ا')
        
        # Normalize Ta Marbuta: ة => ه
        text = text.replace('ة', 'ه')
        
        # Normalize Yeh variants: ى => ي
        text = text.replace('ى', 'ي')
        
        return text.strip()
    
    def is_arabic_diacritic(self, char):
        """Check if a character is an Arabic diacritic"""
        return '\u064B' <= char <= '\u065F' or char == '\u0670'
    
    def simple_search(self, query, limit=10):
        """Basic search using LIKE (current method)"""
        hadiths = self.session.query(Hadith).filter(
            Hadith.text.like(f'%{query}%')
        ).limit(limit).all()
        return hadiths
    
    def normalized_search(self, query, limit=10):
        """
        Search with normalized Arabic text
        Handles different forms of Arabic letters
        """
        normalized_query = self.normalize_arabic(query)
        
        # Get all hadiths and filter in Python (for normalization)
        all_hadiths = self.session.query(Hadith).all()
        results = []
        
        for hadith in all_hadiths:
            normalized_text = self.normalize_arabic(hadith.text)
            if normalized_query.lower() in normalized_text.lower():
                results.append(hadith)
                if len(results) >= limit:
                    break
        
        return results
    
    def multi_word_search(self, query, match_all=True, limit=10):
        """
        Search for multiple words
        match_all=True: All words must be present (AND)
        match_all=False: At least one word must be present (OR)
        """
        words = query.split()
        normalized_words = [self.normalize_arabic(word) for word in words]
        
        all_hadiths = self.session.query(Hadith).all()
        results = []
        
        for hadith in all_hadiths:
            normalized_text = self.normalize_arabic(hadith.text.lower())
            
            if match_all:
                # AND: All words must be present
                if all(word.lower() in normalized_text for word in normalized_words):
                    results.append(hadith)
            else:
                # OR: At least one word must be present
                if any(word.lower() in normalized_text for word in normalized_words):
                    results.append(hadith)
            
            if len(results) >= limit:
                break
        
        return results
    
    def search_by_book(self, query, book_name, limit=10):
        """Search within a specific book"""
        normalized_query = self.normalize_arabic(query)
        
        hadiths = self.session.query(Hadith).join(Book).filter(
            Book.name.like(f'%{book_name}%')
        ).all()
        
        results = []
        for hadith in hadiths:
            normalized_text = self.normalize_arabic(hadith.text)
            if normalized_query.lower() in normalized_text.lower():
                results.append(hadith)
                if len(results) >= limit:
                    break
        
        return results
    
    def search_with_context(self, query, context_chars=100, limit=10):
        """
        Search and return results with context (surrounding text)
        """
        normalized_query = self.normalize_arabic(query)
        all_hadiths = self.session.query(Hadith).all()
        results = []
        
        for hadith in all_hadiths:
            normalized_text = self.normalize_arabic(hadith.text)
            
            # Find position of query in text
            pos = normalized_text.lower().find(normalized_query.lower())
            if pos != -1:
                # Get context around the match
                start = max(0, pos - context_chars)
                end = min(len(hadith.text), pos + len(query) + context_chars)
                
                context = hadith.text[start:end]
                if start > 0:
                    context = "..." + context
                if end < len(hadith.text):
                    context = context + "..."
                
                results.append({
                    'hadith': hadith,
                    'context': context,
                    'position': pos
                })
                
                if len(results) >= limit:
                    break
        
        return results
    
    def smart_search(self, query, limit=10):
        """
        Intelligent search that combines multiple techniques
        1. Try normalized search
        2. Try multi-word search
        3. Return best results
        """
        # First, try normalized search
        results = self.normalized_search(query, limit)
        
        # If not enough results, try multi-word OR search
        if len(results) < limit // 2 and ' ' in query:
            or_results = self.multi_word_search(query, match_all=False, limit=limit)
            # Merge results without duplicates
            result_ids = {h.id for h in results}
            for hadith in or_results:
                if hadith.id not in result_ids:
                    results.append(hadith)
                    result_ids.add(hadith.id)
                if len(results) >= limit:
                    break
        
        return results
    
    def highlight_matches(self, text, query):
        """
        Highlight search terms in the text using HTML formatting.
        Handles Arabic normalization to highlight all variants.
        
        Args:
            text: The hadith text
            query: The search query
            
        Returns:
            Text with highlighted matches in HTML format
        """
        if not query or not text:
            return html.escape(text)
        
        # Get search words and normalize them
        words = [w.strip() for w in query.split() if w.strip()]
        if not words:
            return html.escape(text)
        
        # Find all matches with their positions
        matches = []  # List of (start_pos, end_pos)
        
        for word in words:
            normalized_word = self.normalize_arabic(word).lower()
            if not normalized_word:
                continue
            
            # Remove "ال" prefix if present to match with or without it
            normalized_word_without_al = normalized_word
            if normalized_word.startswith('ال'):
                normalized_word_without_al = normalized_word[2:]
            
            # Try to match both with and without ال
            search_variants = [normalized_word]
            if normalized_word_without_al != normalized_word:
                search_variants.append(normalized_word_without_al)
            
            for search_word in search_variants:
                i = 0
                while i < len(text):
                    # Skip spaces and control characters at start
                    while i < len(text) and (text[i].isspace() or text[i] in '\u200f\u200e' or self.is_arabic_diacritic(text[i])):
                        i += 1
                    
                    if i >= len(text):
                        break
                    
                    # Try to match from this position
                    match_start = i
                    j = i
                    temp_normalized = ""
                    
                    # Build up characters until we match the word
                    while j < len(text) and len(temp_normalized) < len(search_word):
                        char = text[j]
                        
                        # Skip diacritics - they don't count
                        if self.is_arabic_diacritic(char):
                            j += 1
                            continue
                        
                        # Skip RLM/LRM marks
                        if char in '\u200f\u200e':
                            j += 1
                            continue
                        
                        # Skip spaces within word
                        if char.isspace():
                            j += 1
                            continue
                        
                        # Normalize this character
                        normalized_char = self.normalize_arabic(char).lower()
                        if normalized_char:
                            temp_normalized += normalized_char
                        
                        j += 1
                    
                    # Check if we have a match
                    if temp_normalized == search_word:
                        # Found a match from match_start to j
                        # Check if this overlaps with existing matches
                        overlap = False
                        for existing_start, existing_end in matches:
                            if not (j <= existing_start or match_start >= existing_end):
                                overlap = True
                                break
                        
                        if not overlap:
                            matches.append((match_start, j))
                        i = j
                    else:
                        i += 1
        
        # Sort matches by position
        matches.sort()
        
        # Build the result with highlighting
        if not matches:
            return html.escape(text)
        
        result = ""
        last_pos = 0
        
        for start, end in matches:
            # Add text before the match (escaped)
            result += html.escape(text[last_pos:start])
            # Add the match with bold tags (escaped)
            result += '<b>' + html.escape(text[start:end]) + '</b>'
            last_pos = end
        
        # Add remaining text
        result += html.escape(text[last_pos:])
        
        return result
    
    def close(self):
        """Close the session"""
        self.session.close()


def test_search():
    """Test different search methods"""
    searcher = HadithSearcher()
    
    print("=" * 60)
    print("Testing Advanced Hadith Search")
    print("=" * 60)
    
    # Test queries
    queries = [
        "الصلاة",
        "صلاه",  # Without diacritics, different form
        "الصلاة الصيام",  # Multiple words
        "رسول الله"
    ]
    
    for query in queries:
        print(f"\n🔍 Query: {query}")
        print("-" * 60)
        
        # Simple search
        simple = searcher.simple_search(query, limit=2)
        print(f"Simple search: {len(simple)} results")
        
        # Normalized search
        normalized = searcher.normalized_search(query, limit=2)
        print(f"Normalized search: {len(normalized)} results")
        
        # Smart search
        smart = searcher.smart_search(query, limit=2)
        print(f"Smart search: {len(smart)} results")
        
        if smart:
            print(f"\nFirst result:")
            hadith = smart[0]
            preview = hadith.text[:100] + "..." if len(hadith.text) > 100 else hadith.text
            print(f"  {hadith.book.name}")
            print(f"  {preview}")
    
    searcher.close()


if __name__ == "__main__":
    test_search()

