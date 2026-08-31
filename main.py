from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated
import models
from database import engine_object_for_db, temporary_session_object
from sqlalchemy.orm import Session


# CREATES A FASTAPI WEBAPP 
app=FastAPI()
# AUTOMATICALLY CREATES ALL THE TABLES WHEN THE FASTAPI WEBAPP IS STARTED 
models.Declarative_Base_Object.metadata.create_all(bind=engine_object_for_db)

"""
    FASTAPI USES DEPENDENCY INJECTION TO CREATE AND CLOSE A NEW DATABASE SESSION FOR EVERY API CALL 
    THE GET DB FUNCTION ALONG WITH TRY BLOCK IS USED TO TRY TO CREATE A NEW DATABASE SESSION 
    AND THE FINALLY BLOCK ENSURES THE DATABASE SESSION CLOSES ONCE THE WORK IS DONE
    """
def get_db_function():
    db=temporary_session_object()
    try:
        yield db
    finally:
        db.close()

class ChoiceBase(BaseModel):
    choice_text: str
    is_correct: bool

class QuestionBase(BaseModel):
    question_text: str
    choices: List[ChoiceBase]

def main():
    print("Hello from quiz-webapp-using-fastapi-postgresql!")


if __name__ == "__main__":
    main()
