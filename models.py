from sqlalchemy import Column, table, Boolean, String, Integer, ForeignKey
# WE ARE IMPORTING THE DECLARATIVE BASE OBJECT FROM DATABASE.PY FILE
from database import Declarative_Base_Object
"""
    THIS CLASS WILL HANDLE THE CREATION OF THE QUESTIONS TABLE ALONG WITH ALL THE SCHEMAS AND MODELS
    - TABLE
"""
class Questions(Declarative_Base_Object):
    # WE ARE CREATING A TABLE CALLED QUESTIONS 
    __tablename__="questions"
    # CREATING A COLUMN CALLED ID WHICH WILL STORE INTEGERS AND WILL BE THE PRIMARY KEY AND BE INDEXED
    id=Column(Integer, primary_key=True, index=True)
    question_text=Column(String, index=True)

class Choices(Declarative_Base_Object):
    # CREATING A TABLE CALLED CHOICES
    __tablename__="choices"
    # CREATING A COLUMN CALLED ID WHICH STORES INTEGERS AND WILL BE THE PRIMARY KEY AND BE INDEXED
    id=Column(Integer, primary_key=True, index=True)
    # CREATING CHOICES TEXT COLUMN WHICH WILL STORES THE CHOICES AS STRING AND BE INDEXED
    choice_text=Column(String, index=True)
    # CREATING IS_CORRECT COLUMN WHICH WILL STORE IF THE CHOICE SELECTED IS TRUE OR FALSE THAT IS
    # IF THE PICKED CHOICES IS CORRECT OR NOT 
    is_correct=Column(Boolean,default=False)
    # CREATING A FOREIGN KEY TABLE LINKING WITH THE QUESTIONS TABLE 
    question_id=Column(Integer, ForeignKey("questions.id"))