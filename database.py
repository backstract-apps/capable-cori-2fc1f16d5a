

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-c29cf01544a2498c8cdf29b47829db06-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0OTIwMDgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjOTMyLWJhMDEtNzMwNS1iMDhiLWUwYTc5MDA5ODkwNCJdfSwicnciOnsibnMiOlsiMDE5ZWM5MzItYmEwMS03MzA1LWIwOGItZTBhNzkwMDk4OTA0Il19fSwicmlkIjoiNDYwZjcwNzEtZTAyMC00MWRmLWE2MjEtODQ5NWI1NDZlZGYwIn0.iST9_hUKAVA9sYlH6CoRAiVw4z2sB-e-kMu-La9dk73HM_2CZBAMFTSprhxtBUJi9MxggcNW4zqzuC3ltdNYDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

