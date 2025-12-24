from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()


class Book(Base):
    __tablename__ = 'book'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    hadiths = relationship('Hadith', back_populates='book')

class Hadith(Base):
    __tablename__ = 'hadith'
    id = Column(Integer, primary_key=True)
    text = Column(String)
    book_id = Column(Integer, ForeignKey('book.id'))
    book = relationship('Book', back_populates='hadiths')


engine = create_engine('sqlite:///hadith.sqlite3')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)