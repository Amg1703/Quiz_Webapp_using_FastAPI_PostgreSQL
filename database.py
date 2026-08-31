""" IN THIS FILE WE WILL BE CREATING THE ENGINE AND TEMPORARY SESSION TO INITIATE A CONNECTION TO 
    OUR POSTGRESDB AND A DECLARATIVE BASE THAT WILL CREATE ALL THE COLUMNS IN OUR POSTGRESDB
    - ENGINE - IS USED TO HANDLE THE CORE CONNECTION TO OUR POSTGRES DB 
    - SESSION - TEMPORARY DATABASE CONNECTION OR SESSIONS THAT IS CREATED EVERYTIME WE EXECUTE A QUERY 
    - DECLARATIVE BASE - IS THE BASECLASS THAT OUR DATABASE MODELS WILL INHERIT FROM 
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# FORMAT FOR DB URL 
# URL_FOR_DATABASE =  postgres://{username_for_postgres_container}:{password_for_postgres_container}@{host_name}:{port}/{database_name_given_in_pgadmin}
URL_FOR_DATABASE = 'postgresql+psycopg2://postgres:postgres@localhost:5432/quiz_webapp_db'

# CREATING AN ENGINE OBJECT WHICH WILL HANDLE THE CORE CONNECTION WITH OUR DATABASE
engine_object_for_db=create_engine(url=URL_FOR_DATABASE)

# CREATING A SESSION OBJECT WHICH WILL BE THE FACTORY FOR CREATING TEMPORARY DATABASE SESSIONS
temporary_session_object=sessionmaker(autoflush=False, bind=engine_object_for_db)

# BASE CLASS THAT OUR DATABASE MODELS WILL INHERIT FROM 
Declarative_Base_Object=declarative_base()
