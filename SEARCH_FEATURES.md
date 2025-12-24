# Advanced Hadith Search Features 🔍

## Overview

The bot now includes **intelligent Arabic text search** that goes beyond simple text matching.

---

## 🎯 Key Features

### 1. **Arabic Normalization**
The search automatically normalizes Arabic text to find matches regardless of:

- **Diacritics (Tashkeel)**: `الصَّلاَةِ` = `الصلاة` = `صلاه`
- **Alef variants**: `أ`, `إ`, `آ`, `ٱ` → all treated as `ا`
- **Ta Marbuta**: `ة` = `ه`
- **Yeh variants**: `ى` = `ي`

**Example:**
```
Search: صلاه
Finds: الصَّلاَةِ، صلاة، الصلاه
```

### 2. **Multi-Word Search**
Search for multiple words at once:

**AND Search (all words must match):**
```
/search الصلاة الصيام
```
Finds hadiths containing BOTH "الصلاة" AND "الصيام"

**OR Search (at least one word must match):**
```
Used automatically in smart search
```

### 3. **Smart Search**
Combines multiple techniques for best results:
1. First tries normalized search
2. If few results, tries multi-word OR search
3. Returns most relevant results

### 4. **Book-Specific Search**
Search within a specific book:
```python
searcher.search_by_book("الصلاة", "البخاري")
```

### 5. **Context Search**
Get results with surrounding text for better context:
```python
searcher.search_with_context("الصلاة", context_chars=100)
```

---

## 🚀 Usage Examples

### In Telegram Bot

**Simple search:**
```
/search الصلاة
```

**Multi-word search:**
```
/search الصلاة الصيام
```

**Direct text search:**
```
Just type: الإيمان
```
(No need for /search command)

**Without diacritics:**
```
/search صلاه
```
Still finds: الصَّلاَةِ

---

## 📊 Comparison: Old vs New

| Feature | Old Search | New Search |
|---------|-----------|------------|
| Basic text match | ✅ | ✅ |
| Ignores diacritics | ❌ | ✅ |
| Handles Alef variants | ❌ | ✅ |
| Multi-word search | ❌ | ✅ |
| Smart ranking | ❌ | ✅ |
| Arabic-aware | ❌ | ✅ |

---

## 🛠️ Technical Details

### Search Methods Available:

#### 1. `simple_search(query, limit=10)`
Basic SQL LIKE search (old method)
```python
searcher.simple_search("الصلاة", limit=5)
```

#### 2. `normalized_search(query, limit=10)`
Search with Arabic normalization
```python
searcher.normalized_search("صلاه", limit=5)
```

#### 3. `multi_word_search(query, match_all=True, limit=10)`
Search multiple words
```python
# Find hadiths with ALL words
searcher.multi_word_search("الصلاة الصيام", match_all=True)

# Find hadiths with ANY word
searcher.multi_word_search("الصلاة الصيام", match_all=False)
```

#### 4. `search_by_book(query, book_name, limit=10)`
Search within specific book
```python
searcher.search_by_book("الصلاة", "البخاري")
```

#### 5. `search_with_context(query, context_chars=100, limit=10)`
Get results with surrounding text
```python
results = searcher.search_with_context("الصلاة", context_chars=150)
for result in results:
    print(result['context'])  # Shows text around match
```

#### 6. `smart_search(query, limit=10)` ⭐ **Recommended**
Intelligent search combining multiple techniques
```python
searcher.smart_search("الصلاة", limit=10)
```

---

## 💡 Tips for Better Search Results

### ✅ Do:
- Use root words: `صلاة` instead of `صلواتهم`
- Try different forms: `صلاه`, `صلاة`, `الصلاة`
- Use multiple keywords: `الصلاة الصيام`
- Search without diacritics for broader results

### ❌ Don't:
- Don't worry about exact spelling (normalization handles it)
- Don't need to match diacritics exactly
- Don't need to use quotes

---

## 🔬 Testing the Search

Run the test script to see search in action:

```bash
python advanced_search.py
```

This will show you comparison between different search methods.

---

## 🎓 Example Code

### Using in Python Script:

```python
from advanced_search import HadithSearcher

# Create searcher
searcher = HadithSearcher()

# Search
results = searcher.smart_search("الصلاة", limit=10)

# Display results
for hadith in results:
    print(f"Book: {hadith.book.name}")
    print(f"Text: {hadith.text[:100]}...")
    print("-" * 50)

# Clean up
searcher.close()
```

### Using in Telegram Bot:

The bot automatically uses smart search when you:
- Use `/search` command
- Send any text message

---

## 🚀 Future Enhancements (Optional)

Possible improvements:
1. **Full-Text Search (FTS5)**: SQLite's built-in full-text search
2. **Root-based search**: Arabic morphological analysis
3. **Relevance scoring**: Rank results by relevance
4. **Fuzzy matching**: Find similar words
5. **Boolean operators**: Support `AND`, `OR`, `NOT`
6. **Phrase search**: Exact phrase matching with quotes

---

## 📝 Performance Notes

- **Current**: Searches all hadiths in memory (good for < 50,000 hadiths)
- **For larger databases**: Consider implementing FTS5 or indexing

---

## 🤝 Contributing

To add more search features:
1. Edit `advanced_search.py`
2. Add your method to `HadithSearcher` class
3. Update bot integration in `main.py`
4. Test thoroughly with Arabic text

---

بارك الله فيكم 🤲

