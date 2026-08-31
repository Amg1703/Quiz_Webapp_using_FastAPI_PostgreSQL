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
def get_db_session_function():
    # WE ARE CREATING A TEMPORARY DB SESSION USING THE TRY BLOCK
    db_temporary_session=temporary_session_object()
    try:
        yield db_temporary_session
    # ONCE WE ARE DONE WITH EXECUTING THE SQL QUERY THROUGH THE ORM ENGINE AND SESSION THE SESSION
    # IS CLOSED
    finally:
        db_temporary_session.close()

""" DONT CONFUSE THESE CLASSES OF CHOISEBASE AND QUESTIONBASE WITH THE CLASSES CREATED IN MODELS.PY
    - THESE CLASSES ARE PYDANTIC BASEMODEL CLASSES USED FOR VALIDATING THE DATA COMING FROM THE ENDPOINT
      ENTERED BY THE USERS TO CHECK IF THE DATA TYPED ENTERED IS VALID 
    """
class ChoiceBase(BaseModel):
    choice_text: str
    is_correct: bool

class QuestionBase(BaseModel):
    question_text: str
    choices: List[ChoiceBase]

""" 
    WE ARE CREATING AN ANNOTATED SESSION DEPENDENCY OBJECT WHICH WILL BE USED AS SESSION INFORMATION
    WHICH IS NEED FOR THE API ENDPOINTS AND WE WILL PASS THIS OBJECT AS THE SESSION INFORMATION
    WHILE CALLING THE API 
    - HERE WE ARE ESSENTIALLY DECOUPLING BUSINESS LOGIC AND RESOURCE MANAGEMENT, LIKE DATABASE SESSIONS
    - INSTEAD OF HARDCODING DATABASE SESSIONS OR AUTH CHECKS IN THE ENDPOINTS DEPENDS() TELLS
      FASTAPI TO RESOLVE THE DEPENDENCIES BEFORE ENDPOINT RUNS 
    - FASTAPI HANDLES CREATING SESSION, CACHING (PER REQUEST) AND CLOSING THE SESSION
    - WHY ANNOTATED? IT IS USED TO IMPROVE CODE READABILITY AND TYPE SAFETY 
    - YOU CAN DEFINE A TYPE ALIAS LIKE DB_SESSION_DEPENDENCY AND REUSE IT ACROSS MULTIPLE ENDPOINTS
      WITHOUT REPEATING THE DEPENDS() CALL 
    - KEEPS YOUR ENDPOINT FUNCTION SIGNATURES CLEAN BY SEPERATING TYPE HINT FROM THE DEPENDENCY META DATA 
"""
db_session_dependency=Annotated[Session, Depends(get_db_session_function)]

"""
    CREATING A POST API REQUEST WHICH IS USED FOR CREATING AND LOADING DATA INTO THE DATABASE
    - 1, THE PATH NAMES IS QUESTION
    - 2, THE MODELS.QUESIONS IS USED FOR MAPPING THE INCOMING PYDANTIC PAYLOAD TO THE SQLALCHEMY MODEL
    - 3, THEN WE ARE COMMITTING THE DB SESSION 
    - 4, WE ARE REFRESHING THE SESSION THE SESSION TO GET THE NEWLY GENERATED ID 
"""
@app.post(path="/questions/")
# THE API ENDPOINT WILL BE ASYNCHRONOUS AND WE ARE MAPPING THE INCOMING USER INPUT WITH THE PYDANTIC 
# TO GET THE USER INPUT VALIDATED BY PYDANTIC AND THE DB_SESSION OBJECT IS INHERITTED FROM THE ANNOTATED
# OBJECT CREATED ABOVE
async def create_question(incoming_question_and_choices: QuestionBase, db_session: db_session_dependency):
    """ 
        INSERTING QUESTIONS TEXT INTO THE DATABASE
    """
    # MATCHING THE INCOMING VALIDATED PYDANTIC LOAD TO THE SQLALCHEMY MODEL'S SCHEMA
    # LEFT SIDE WILL BE SQLALCHEMY MODEL SCHEMA AND THE RIGHT SIDE WILL THE INCOMING PYDANTIC PAYLOAD
    db_questions_to_be_loaded=models.Questions(question_text=incoming_question_and_choices.question_text)
    # ADDING THE MATCHED SQLALCHEMY MODELS SCHEMA VALUES TO THE POSTGRES DB 
    db_session.add(db_questions_to_be_loaded)
    # COMMITTING THE CHANGES TO THE DB SESSION
    db_session.commit()
    # REFRESHING THE DB TO FETCH THE NEWLY GENERATED ID 
    # THIS NEWLY GENERATED ID WILL BE USED TO FED THE QUESTION ID FIELD IN THE CHOICES TABLE
    db_session.refresh(db_questions_to_be_loaded)

    """
        INSERTING THE CHOICES TEXT AND IF THEY ARE CORRECT OR NOT INTO THE DB 
        - 1, WE USE A FOR LOOP TO ITERATE THROUGH THE INCOMING VALIDATED QUESTIONS AND CHOICES
            PAYLOAD BUT IT WILL CONSIST OF BOTH THE QUESTION TEXT AND CHOICE TEXT 

    """

    for every_question_and_choices_input in incoming_question_and_choices.choices:
        # LEFT SIDE WILL BE SQLALCHEMY MODEL SCHEMA AND THE RIGHT SIDE WILL THE INCOMING PYDANTIC PAYLOAD
        db_choices_to_be_loaded=models.Choices(choice_text=every_question_and_choices_input.choice_text,
                                       is_correct=every_question_and_choices_input.is_correct,
                                       # AS SAID EARLIER WE FETCHED THIS NEWLY GENERATED ID WHEN 
                                       # REFRESHED THE DB SESSION
                                       question_id=db_questions_to_be_loaded.id
                                       )
        db_session.add(db_choices_to_be_loaded)
    db_session.commit()
"""
    ITS A GET API ENDPOINT USED TO FETCH QUESTIONS BASED ON THE REQUESTED QUESTION ID 
    - THE QUESTION ID IS PRESENTED IN THE API CALL BY THE USER 
    - THE DB SESSION OBJECT IS THE TEMPORARY DB SESSION DEPENDENCY CREATED ABOVE 
    - WE RUN QUERY USING THE DB SESSION ON THE MODELS.QUESTION TABLE THAT MATCHES THE SUPPLIED 
      QUESTION ID AND THE FIRST QUESTION CORRESPONDING TO THE QUESTION ID IS FETCHED AND DISPLAYED
"""
@app.get(path="/questions/{question_id}")
async def fetch_questions(question_id: int, db_session: db_session_dependency):
    """
    THE DB SESSION FIRST QUERIES THE REQUIRED TABLE FIRST FROM MODELS.PY
    AND THEN FILTER BASED ON THE WHICH QUESTIONS MATCHES THE REQUESTED QUESTION ID FROM THE API CALL 
    AND THE FIRST ONE IS RETURNED BY FIRST() FUNCTION OF THE SQLALCHEMY 
    - THIS IS JUST FOR UNDERSTANDING THE MENTAL MODEL OF WRITING THE QUERY
    - AS YOU KNOW SQL ENGINE OPERATES DIFFERENTLY BASED ON RELATIONAL ALGEBRA REFER DBMS UNI LECTURE NOTES
    """
    result=db_session.query(models.Questions).filter(models.Questions.id==question_id).first()
    # IF THE RESULT IS NONE WE RETURN A HTTPEXCEPTION 404 THAT REQUESTED QUESTION ID WAS NOT FOUND
    if result is None:
        return HTTPException(status_code=404, detail="Question with requested question id was not found")
    return result

"""

"""
@app.get(path="/choices/{question_id}")
async def fetch_choices(question_id: int, db_session: db_session_dependency):
    """
        THE DB SESSION FIRST QUERIES THE REQUIRED TABLE FROM MODELS.PY
        AND THEN WE FILTER BASED ON THE CHOICES THAT MATCHES THE QUESTION ID AND ALL OF THE 
        CHOICES WILL FETCHED AND RETURNED BY THE ALL() FUNCTION OF SQLALCHEMY
         - THIS IS JUST FOR UNDERSTANDING THE MENTAL MODEL OF WRITING THE QUERY USING SQLALCHEMY
        - AS YOU KNOW SQL ENGINE OPERATES DIFFERENTLY BASED ON RELATIONAL ALGEBRA REFER DBMS UNI LECTURE NOTES
    """
    result=db_session.query(models.Choices).filter(models.Choices.question_id==question_id).all()
    if result is None:
        return HTTPException(status_code=404, detail="Choices corresponding to the question id was not found")
    return result


def main():
    print("Hello from quiz-webapp-using-fastapi-postgresql!")


if __name__ == "__main__":
    main()
