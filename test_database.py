"""
Quick test script to check if database has hadiths
"""
from Model import Book, Hadith, Session

def test_database():
    session = Session()
    
    # Count books
    book_count = session.query(Book).count()
    print(f"📚 عدد الكتب في قاعدة البيانات: {book_count}")
    
    # Count hadiths
    hadith_count = session.query(Hadith).count()
    print(f"📖 عدد الأحاديث في قاعدة البيانات: {hadith_count}")
    
    if book_count == 0 or hadith_count == 0:
        print("\n⚠️ قاعدة البيانات فارغة!")
        print("قم بتشغيل: python add_books.py")
        return False
    
    # Show books
    print("\n📚 الكتب المتاحة:")
    books = session.query(Book).all()
    for book in books:
        count = len(book.hadiths)
        print(f"  • {book.name} - {count} حديث")
    
    # Show a random hadith
    print("\n📖 مثال على حديث من قاعدة البيانات:")
    hadith = session.query(Hadith).first()
    if hadith:
        text = hadith.text[:200] + "..." if len(hadith.text) > 200 else hadith.text
        print(f"  {text}")
        print(f"  [من: {hadith.book.name}]")
    
    session.close()
    print("\n✅ قاعدة البيانات جاهزة!")
    return True

if __name__ == "__main__":
    test_database()

