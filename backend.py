from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# creates file called system_monitor.db to store data
SQLALCHEMY_DATABASE_URL = "sqlite:///./system_monitor.db"

# The engine is the actual connection to the file.
# connect_args is needed only for SQLite to allow multiple threads.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

#creates session for updating database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

#creates the log for the database
class SystemLog(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(String, index=True)
    cpu_usage = Column(Float)
    ram_usage = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

#checks that the data the Agent sends is valid 
class LogRequest(BaseModel):
    server_id: str
    cpu: float
    ram: float

#api app
app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"status": "System Monitor API is online"}

#sends post request
@app.post("/log")
def log_metrics(log: LogRequest):
    db = SessionLocal()
    
    db_log = SystemLog(
        server_id=log.server_id,
        cpu_usage=log.cpu,
        ram_usage=log.ram
    )
    
    #adds changes
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    db.close()
    
    return {"message": "Log received", "id": db_log.id}

#for charts
@app.get("/stats/{server_id}")
def get_stats(server_id: str):
    db = SessionLocal()
    logs = db.query(SystemLog).filter(SystemLog.server_id == server_id).limit(100).all()
    db.close()
    return logs