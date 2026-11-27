from app.database import Base
from sqlalchemy import Column, String, Uuid
from uuid import uuid4


class User(Base):
    __tablename__="users"

    id = Column(Uuid, primary_key=True, default=uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)