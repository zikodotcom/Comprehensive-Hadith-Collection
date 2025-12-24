from Model import Book, Hadith, engine, Session
import requests
import json



# Get data from json and save to database
def get_data_from_json(url, book_name):
    # Create a session instance
    session = Session()
    
    book = Book(name=book_name)
    session.add(book)
    session.commit()
    
    with open(url, 'r', encoding='utf-8') as file:
        data = json.load(file, strict=False)
    
    for item in data:
        new_hadith = ''
        for hadith in item:
            if isinstance(hadith, str):
                new_hadith += hadith
        hadith = Hadith(text=new_hadith, book_id=book.id)
        session.add(hadith)
    
    session.commit()
    session.close()  # Good practice to close the session


get_data_from_json('muslim.json', 'صحيح مسلم')

# def search_hadith(query):
#     session = Session()
#     hadith = session.query(Hadith).filter(Hadith.text.like(f'%{query}%')).first()
#     print(hadith.text)
#     with open('hadith.txt', 'a', encoding='utf-8') as file:
#         file.write(hadith.text + '\n')
#     session.close()

# query = input('Enter a query: ')
# search_hadith(query)
