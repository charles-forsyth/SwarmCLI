
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Bot(Base):
    __tablename__ = 'bots'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    role = Column(String)

engine = create_engine('sqlite:///bots_collaborator.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()
